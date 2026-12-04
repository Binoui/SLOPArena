using System;
using System.Linq;
using System.Reflection;
using Xunit;

namespace SlopArena.Shared.Tests;

public sealed class TickTimingTests
{
    static readonly Type[] WholeTicks = { typeof(byte), typeof(ushort), typeof(uint), typeof(int) };

    [Fact]
    public void FighterStateTimersCountWholeTicks()
    {
        var offenders = typeof(CharacterState)
            .GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
            .Where(field => field.Name.EndsWith("Ticks", StringComparison.Ordinal) && !WholeTicks.Contains(field.FieldType))
            .Select(field => $"{field.Name} is {field.FieldType.Name}");
        Assert.Empty(offenders);
    }

    [Fact]
    public void DefenseTimingConstantsCountWholeTicks()
    {
        var offenders = typeof(DefenseConfig)
            .GetFields(BindingFlags.Public | BindingFlags.Static)
            .Where(field => field.IsLiteral && field.Name.EndsWith("Ticks", StringComparison.Ordinal)
                && !WholeTicks.Contains(field.FieldType))
            .Select(field => $"{field.Name} is {field.FieldType.Name}");
        Assert.Empty(offenders);
    }
}
