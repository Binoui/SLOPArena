using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using Xunit;

namespace SlopArena.Shared.Tests;

/// <summary>
/// Guards the baked-arena pipeline (issue #77): every shipped .arena file must
/// parse and carry real ground collision, and the file-driven ArenaRegistry
/// must serve them (no hardcoded fallback — Simulation grounded entities at
/// KillHeight + 1 when a stage had no baked heightmap). These tests fail at
/// bake/commit time instead of at the player's feet.
/// </summary>
public class ArenaShippingTests
{
    /// <summary>Repo root: tests run from tests/Shared.Tests/bin/Debug/net8.0/ (5 dirs up).</summary>
    private static string RepoRoot()
    {
        string root = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", ".."));
        Assert.True(Directory.Exists(Path.Combine(root, "data", "arenas")),
            $"repo data/arenas not found from {root} — are the baked arenas committed?");
        return root;
    }

    public static IEnumerable<object[]> ArenaFiles()
    {
        foreach (string file in Directory.GetFiles(Path.Combine(RepoRoot(), "data", "arenas"), "*.arena"))
            yield return new object[] { Path.GetFileName(file) };
    }

    [Theory]
    [MemberData(nameof(ArenaFiles))]
    public void ShippedArena_ParsesAndHasGroundCollision(string fileName)
    {
        string path = Path.Combine(RepoRoot(), "data", "arenas", fileName);
        var arenaOpt = ArenaBinaryFormat.LoadFromFile(path);
        Assert.True(arenaOpt.HasValue, $"failed to parse {fileName}");
        ArenaDefinition arena = arenaOpt.Value;

        Assert.NotNull(arena.Heightmap.Data);
        Assert.NotNull(arena.CollisionTriangles);
        Assert.NotEmpty(arena.CollisionTriangles);

        foreach (SpawnPoint spawn in arena.SpawnPoints)
        {
            float surface = arena.Heightmap.Sample(spawn.X, spawn.Z);
            Assert.True(surface > float.MinValue / 2f,
                $"{fileName}: no ground surface under spawn ({spawn.X:F1},{spawn.Z:F1})");
            Assert.True(surface > arena.KillHeight,
                $"{fileName}: ground {surface:F2} at spawn is below the blast zone {arena.KillHeight}");
            // Bug signature: Heightmap.Data == null makes Simulation ground at KillHeight + 1.
            Assert.NotEqual(arena.KillHeight + 1f, surface, precision: 2);
        }
    }

    /// <summary>
    /// Every stage the picker roster offers ships whole: a baked PvP arena with collision, its
    /// Resources prefab and its stage-select thumbnail are in the repository, so a fresh clone
    /// and a release build both show it. The release turns the same list into Master's admission.
    /// </summary>
    [Fact]
    public void PickerRoster_StagesShipWithArenaPrefabAndThumbnail()
    {
        string root = RepoRoot();
        string resources = Path.Combine(root, "client", "Unity", "Assets", "Resources");
        using var roster = JsonDocument.Parse(File.ReadAllText(Path.Combine(resources, "Stages", "roster.json")));
        string[] picker = roster.RootElement.GetProperty("picker").EnumerateArray().Select(x => x.GetString()!).ToArray();
        Assert.NotEmpty(picker);
        Assert.Equal(picker.Length, picker.Distinct().Count());
        foreach (string stage in picker)
        {
            var arena = ArenaBinaryFormat.LoadFromFile(Path.Combine(root, "data", "arenas", stage + ".arena"));
            Assert.True(arena.HasValue, $"{stage}: the roster offers it but data/arenas/{stage}.arena does not load");
            Assert.Equal(ArenaPurpose.PvP, arena.Value.Purpose);
            Assert.NotEmpty(arena.Value.CollisionTriangles);
            Assert.True(File.Exists(Path.Combine(resources, "Stages", stage + ".prefab")), $"{stage}: Resources/Stages/{stage}.prefab is missing");
            Assert.True(File.Exists(Path.Combine(resources, "UI", "Stages", stage + ".png")), $"{stage}: its stage-select thumbnail is missing");
        }
    }

    [Fact]
    public void DirectLoad_CollisionQueriesCullDistantGeometry()
    {
        var source = new ArenaDefinition
        {
            MinX = 0, MaxX = 24, MinZ = 0, MaxZ = 4, KillHeight = -4,
            CollisionTriangles = new[]
            {
                new CollisionTriangle { AX = 0, AZ = 0, BX = 0, BZ = 2, CX = 2, CZ = 0 },
                new CollisionTriangle { AX = 20, AZ = 0, BX = 20, BZ = 2, CX = 22, CZ = 0 }
            }
        };
        var loaded = ArenaBinaryFormat.Deserialize(ArenaBinaryFormat.Serialize(source));
        Assert.True(loaded.HasValue);
        var arena = loaded.Value;
        var candidates = new int[source.CollisionTriangles.Length];

        int count = ArenaCollision.GetCandidateTrianglesForAabb(
            0, -1, 0, 2, 1, 2, in arena, candidates);

        Assert.Equal(new[] { 0 }, candidates.AsSpan(0, count).ToArray());
        Assert.Equal(0, ArenaCollision.GetCandidateTrianglesForAabb(
            40, -1, 0, 42, 1, 2, in arena, candidates));
        Assert.Equal(ArenaBinaryFormat.Serialize(source), ArenaBinaryFormat.Serialize(arena));
    }

    [Fact]
    public void Registry_AfterLoadFromDirectory_ServesBakedArenas()
    {
        ArenaRegistry.LoadFromDirectory(Path.Combine(RepoRoot(), "data", "arenas"));
        Assert.Null(ArenaRegistry.Get("no-such-arena-xyz"));
        Assert.True(ArenaRegistry.Get("slop_pit").HasValue);
        Assert.True(ArenaRegistry.Get("splash_deck").HasValue);
        Assert.True(ArenaRegistry.Get("after_hours").HasValue);
        Assert.True(ArenaRegistry.Get("table_manners").HasValue);
        Assert.True(ArenaRegistry.Get("last_stop").HasValue);
        Assert.True(ArenaRegistry.Get("training").HasValue);
        Assert.Null(ArenaRegistry.Get("square"));
        Assert.Null(ArenaRegistry.Get("steps"));
        Assert.Null(ArenaRegistry.Get("colosseum"));
    }

    [Theory]
    [MemberData(nameof(ArenaFiles))]
    public void ShippedArena_ResolvesSideAndTopBlastLines(string fileName)
    {
        // Every shipped stage must have real side/top kill lines (issue: side/top blast
        // zones were missing — only void death). Baked arenas carry meaningful bounds,
        // so the auto-derivation must produce finite lines strictly beyond the mesh.
        string path = Path.Combine(RepoRoot(), "data", "arenas", fileName);
        var arenaOpt = ArenaBinaryFormat.LoadFromFile(path);
        Assert.True(arenaOpt.HasValue, $"failed to parse {fileName}");
        ArenaDefinition arena = arenaOpt.Value;

        var lines = ArenaCollision.ResolveBlastLines(in arena);

        Assert.True(lines.KillTop < float.PositiveInfinity,
            $"{fileName}: top blast line is inactive");
        Assert.True(lines.KillTop > arena.Heightmap.Data.Max(),
            $"{fileName}: top line {lines.KillTop} not above highest surface {arena.Heightmap.Data.Max()}");
        Assert.True(lines.KillMinX < arena.MinX,
            $"{fileName}: min X line {lines.KillMinX} not beyond mesh {arena.MinX}");
        Assert.True(lines.KillMaxX > arena.MaxX,
            $"{fileName}: max X line {lines.KillMaxX} not beyond mesh {arena.MaxX}");
        Assert.True(lines.KillMinZ < arena.MinZ,
            $"{fileName}: min Z line {lines.KillMinZ} not beyond mesh {arena.MinZ}");
        Assert.True(lines.KillMaxZ > arena.MaxZ,
            $"{fileName}: max Z line {lines.KillMaxZ} not beyond mesh {arena.MaxZ}");
    }
}
