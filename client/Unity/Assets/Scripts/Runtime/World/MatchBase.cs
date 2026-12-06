using System.Linq;
using System;
using System.Collections.Generic;
using Unity.Cinemachine;
using UnityEngine;
using SlopArena.Shared;
using SlopArena.Client.Camera;
using SlopArena.Client.Combat;
using SlopArena.Client.UI;
using SlopArena.Client.Input;
using SlopArena.Client.Entities;
using SlopArena.Client.Animation;
using SlopArena.Client.Simulation;

namespace SlopArena.Client.World
{
    public abstract class MatchBase : MonoBehaviour
    {
        public static MatchBase Active { get; private set; }

        public System.Collections.Generic.IReadOnlyList<FeedbackFighter> DescribeFeedbackFighters()
        {
            var result = new System.Collections.Generic.List<FeedbackFighter>();
            foreach (var pair in _fighterContent)
            {
                if (result.Count == 4) break;
                var entry = pair.Value.Content;
                if (entry != null && pair.Key != 0)
                    result.Add(new FeedbackFighter(pair.Key, entry.Identity.PackageId, entry.Identity.Version, entry.Identity.CookedContentHash));
            }
            return result.AsReadOnly();
        }

        protected virtual void Awake() => Active = this;

        // Subclasses provide the bridge (local sim or network)
        protected abstract ISimulationBridge Bridge { get; }

        /// <summary>The simulation's body pose clock for a fighter's renderer (ServerSimulation.GetBodyClock).</summary>
        protected BodyPoseClock BodyClock(ulong id) => Bridge?.World?.GetBodyClock(id) ?? default;

        [Header("Entities")]
        [SerializeField] protected PlayerRenderer _playerRenderer;

        [Header("Player Character Assets (drag-drop — fallback to Resources.Load if empty)")]
        [SerializeField] private GameObject _playerModelPrefab;
        [SerializeField] private CharacterAnimationConfig _playerAnimConfig;
        [SerializeField] private WeaponAttachConfig _playerWeaponConfig;

        [Header("Input")]
        [SerializeField] protected InputController _inputController;
        [SerializeField] protected CameraMount _cameraMount;
        [Header("Aiming")]
        [SerializeField] protected AimHandler _aimHandler;
        [SerializeField] protected HUDManager _hudManager;
        [SerializeField] private Texture2D _crosshairTexture;
        [SerializeField] private float _crosshairSize = 32f;

        // Read from MatchConfig so PvP can use the master-assigned entity ID
        // (issue #35); training leaves it at the default 1.
        protected static ulong PlayerEntityId => MatchConfig.LocalEntityId;

        // Seams a Replay overrides; each live default is the behaviour before the seam existed.
        /// <summary>The fighter the camera frames and the indicators centre on.</summary>
        protected virtual ulong FocusEntityId => PlayerEntityId;
        /// <summary>Stocks after which a fighter leaves the camera framing; null when the Match has no stock limit.</summary>
        protected virtual int? FramingMaxStocks
            => MatchConfig.Mode == GameMode.Solo && !MatchConfig.IsLocalMayhem
                || MatchConfig.Mode == GameMode.PvP && MatchConfig.Format == MatchFormat.Stock
                ? MatchConfig.MaxStocks : null;
        protected virtual SlopballCamp CampOf(ulong id)
            => MatchConfig.Format == MatchFormat.SlopballVersus && MatchConfig.Camps.TryGetValue(id, out var camp)
                ? camp : SlopballCamp.None;
        protected virtual string MusicArenaName => MatchConfig.ArenaName;
        /// <summary>Whether the pause menu stops time; online play keeps simulating behind it.</summary>
        protected virtual bool FreezesOnPause => this is not PvPMatch;
        /// <summary>A Replay never rumbles the viewer's controller.</summary>
        public virtual bool DrivesControllerFeedback => true;
        /// <summary>A paused Replay still orbits and zooms its camera, so camera input reads unscaled time.</summary>
        public virtual bool CameraUsesUnscaledTime => false;
        protected IReadOnlyDictionary<ulong, PlayerRenderer> Fighters => _fighters;

        /// <summary>
        /// Presentation only, once the outcome is final and the simulation has stopped: winners hold their victory
        /// pose, everyone else their defeat pose, and the camera eases onto the first winner. Fighters whose package
        /// binds no such clip keep their last pose.
        /// </summary>
        protected void PresentEnding(IReadOnlyCollection<ulong> winners, bool posesForOthers = true)
        {
            ulong first = winners.Count > 0 ? winners.Min() : ulong.MaxValue;
            PlayerRenderer shot = null;
            foreach (var pair in _fighters)
            {
                if (pair.Value == null) continue;
                bool won = winners.Contains(pair.Key);
                if (won || posesForOthers) pair.Value.PlayEndingPose(won);
                if (pair.Key == first) shot = pair.Value;
            }
            if (shot != null && _cameraMount != null)
                _cameraMount.FrameEnding(shot.transform.position + Vector3.up * EndingShotHeight, shot.transform.eulerAngles.y);
        }

        /// <summary>How long the ending (poster, then victory/defeat poses) holds before the Results page.</summary>
        protected const float EndingHoldSeconds = 3.5f;

        /// <summary>Chest height above a fighter's feet for the ending shot.</summary>
        private const float EndingShotHeight = 0.95f;

        private int _silentOutput;
        /// <summary>True inside <see cref="SilenceOutput"/>; read through <see cref="PresentationOutput"/>.</summary>
        public bool OutputSilent => _silentOutput > 0;
        /// <summary>Presenters run as usual but no sound or rumble starts until the scope ends.</summary>
        protected OutputSilence SilenceOutput() => new(this);

        protected readonly struct OutputSilence : IDisposable
        {
            private readonly MatchBase _match;
            internal OutputSilence(MatchBase match) { _match = match; match._silentOutput++; }
            public void Dispose() => _match._silentOutput--;
        }

        protected bool _showCrosshair;
        protected CharacterDefinition _playerDef = null!;
        protected UnityEngine.Camera _mainCamera;
        private readonly TimelinePresentationDispatcher _timelinePresentations = new();
        private readonly BonkSpecialPresenter _bonkSpecials = new();

        protected virtual void LateUpdate()
        {
            if (Bridge != null) _bonkSpecials.Present(Bridge, _fighters);
        }
        private TetherRopePresenter? _tetherRopes;
        private TetherRopePresenter TetherRopes => _tetherRopes ??= gameObject.AddComponent<TetherRopePresenter>();
        private readonly Dictionary<ulong, WeaponAttach> _weapons = new();
        private readonly Dictionary<ulong, PlayerRenderer> _fighters = new();
        private readonly Dictionary<ulong, FighterAppearance> _fighterContent = new();
        public FighterAppearance? FighterFor(ulong entityId) => _fighterContent.TryGetValue(entityId, out var fighter) ? fighter : null;
        public string ContentFailure { get; private set; } = "";
        private bool _contentRejected;
        protected bool RejectContent(string reason)
        {
            _contentRejected = true;
            enabled = false;
            ContentFailure = reason;
            if (Application.isPlaying) ClientSession.RejectMatchStart($"{GetType().Name}: {reason}");
            else Debug.LogError($"[{GetType().Name}] {reason}");
            return false;
        }
        protected bool BindFighter(ulong entityId, MatchContentEntry entry)
        {
            if (entry == null) return RejectContent($"Fighter content is missing for entity {entityId}.");
            if (_fighterContent.TryGetValue(entityId, out var previous) && previous.Revision != entry.Identity)
                return RejectContent($"Fighter revision changed for entity {entityId} ({entry.Identity.PackageId}).");
            try
            {
                _fighterContent[entityId] = FighterPresentation.Resolve(entry);
                return true;
            }
            catch (System.Exception error)
            { return RejectContent($"Fighter presentation unavailable for entity {entityId} ({entry.Identity.PackageId}): {error.Message}"); }
        }
        protected FighterUiArt ArtFor(ulong entityId)
        {
            if (FighterFor(entityId) is { } fighter) return fighter.Art;
            RejectContent($"Fighter content is not bound for entity {entityId}.");
            return FighterPresentation.Unavailable("Unavailable fighter");
        }
        private ArenaDefinition _fighterArena;
        private GameObject _fighterIndicator;
        private readonly HashSet<ulong> _activeSwordOwners = new();
        protected MatchPauseMenu _pauseMenu;
        private Mesh _cameraCollisionMesh;

        /// <summary>True while the in-match pause menu is open (issue #77).</summary>
        protected bool IsPaused => _pauseMenu != null && _pauseMenu.IsPaused;

        protected abstract void OnMatchStart();
        protected abstract void OnMatchFixedUpdate();

        private void Start()
        {
            UISFX.PlayMatchMusic(MusicArenaName);
            _pauseMenu = gameObject.AddComponent<MatchPauseMenu>();
            _pauseMenu.Init(_cameraMount, _inputController, LeaveMatch,
                _hudManager != null ? _hudManager.Document : null,
                freezeSimulation: FreezesOnPause, onRetry: PauseRetry);
            OnMatchStart();
            if (_contentRejected) { enabled = false; return; }
            if (enabled) RebuildFighterIndicators();
            gameObject.AddComponent<MatchVisualStyle>().Apply();
        }
        private void FixedUpdate()
        {
#if UNITY_EDITOR
            if (CaptureStepping) return;
#endif
            OnMatchFixedUpdate();
            UpdateCameraFraming();
        }

#if UNITY_EDITOR
        protected virtual bool CaptureStepping => false;
        protected void StepForCapture()
        {
            OnMatchFixedUpdate();
            UpdateCameraFraming();
        }

        public void ClearCapturePresentation() => ResetSimulationPresentation();
#endif

        private readonly List<FramingSubject> _framingSubjects = new();

        private void UpdateCameraFraming()
        {
            if (_cameraMount == null || _playerRenderer == null || Bridge == null) return;

            var states = Bridge.GetAllStates();
            ulong focus = FocusEntityId;
            if (!states.TryGetValue(focus, out var player)) return;
            var playerPosition = new Vector3(player.PX, player.PY, player.PZ);
            var bounds = new Bounds(playerPosition, Vector3.zero);
            Vector3? target = null;
            _framingSubjects.Clear();
            float nearestDistance = float.PositiveInfinity;
            ulong nearestId = ulong.MaxValue;
            int? maxStocks = FramingMaxStocks;
            foreach (var pair in states)
            {
                if (pair.Key == focus || maxStocks is { } stocks && pair.Value.Deaths >= stocks)
                    continue;
                var state = pair.Value;
                var position = new Vector3(state.PX, state.PY, state.PZ);
                bounds.Encapsulate(position);
                _framingSubjects.Add(new FramingSubject(pair.Key, position,
                    !state.IsGrounded && (state.HitstunTicks > 0 || state.InPostHitstunFlight),
                    SeatColours.ForFighter(pair.Key, _fighters.TryGetValue(pair.Key, out var renderer) ? renderer.PlayerNumber : 2)));
                // Prefer Shared's selected target. The nearest fallback is camera-only:
                // it never changes target selection, facing, or attack admission.
                float distance = (position - playerPosition).sqrMagnitude;
                if (pair.Key == player.TargetEntityId)
                {
                    target = position;
                    nearestDistance = -1f;
                }
                else if (distance < nearestDistance || distance == nearestDistance && pair.Key < nearestId)
                {
                    target = position;
                    nearestDistance = distance;
                    nearestId = pair.Key;
                }
            }
            _cameraMount.SetFramingSubjects(playerPosition, target, bounds, player.IsGrounded, _framingSubjects);
        }
        protected virtual void OnDestroy()
        {
            if (Active == this) Active = null;
            foreach (var lease in _madeFighterLeases) Workshop.FighterPresentationReleases.AfterRenderers(lease);
            _madeFighterLeases.Clear();
            PresentationFloor.Clear();
            _aimHandler?.ResetPresentation();
            _timelinePresentations.Clear();
            _bonkSpecials.Clear();
            foreach (var weapon in _weapons.Values)
                if (weapon != null) weapon.SetHitboxTrailActive(false);
            _weapons.Clear();
            _fighters.Clear();
            _fighterContent.Clear();
            if (_cameraCollisionMesh != null)
                Destroy(_cameraCollisionMesh);
        }

        // ── Leave match (pause menu) ─────────────────────────────────────────

        /// <summary>
        /// Pause-menu "LEAVE MATCH": mode-specific early exit (issue #210).
        /// Solo and Training return to the frontend Fighter Select page with
        /// their local choices retained; PvPMatch overrides this to leave its
        /// GameServer membership. The persistent chat connection survives.
        /// The UDP client cleans itself up on scene unload.
        /// </summary>
        protected virtual void LeaveMatch()
        {
            FrontendController.Show(FrontendPage.FighterSelect);
        }

        /// <summary>Arcade challenges offer a full fresh attempt from the pause menu; other modes do not.</summary>
        protected virtual Action PauseRetry => null;

        // ── Shared setup helpers ────────────────────────────────────────────

        private readonly List<Workshop.MadeFighterPresentation.Lease> _madeFighterLeases = new();

        protected bool SetupPlayerRenderer(MatchContentEntry entry, ArenaDefinition arena)
            => SetupRenderer(_playerRenderer, entry, arena, PlayerEntityId, true);

        protected bool SetupRenderer(
            PlayerRenderer renderer, MatchContentEntry entry, ArenaDefinition arena,
            ulong entityId, bool local)
        {
            if (renderer == null || entry == null)
            {
                return RejectContent("Renderer and content entry are required.");
            }

            var appearance = FighterFor(entityId);
            if (appearance == null) return RejectContent($"Renderer requested unbound fighter entity {entityId}.");
            if (appearance.Revision != entry.Identity)
                return RejectContent($"Renderer requested a different fighter revision for entity {entityId}.");
            var def = entry.Definition;
            CharacterAnimationCatalog animationCatalog = null;
            GameObject rig = null;
            WeaponAttachConfig cookedWeaponConfig = null;
            if (entry.CookedCharacterPackage != null &&
                !CookedCharacterClientAssetResolver.TryResolve(entry, out animationCatalog, out rig, out cookedWeaponConfig, out var error))
            {
                return RejectContent($"Cooked client assets failed for {entry.Identity.PackageId}: {error}");
            }

            // A made fighter's model, clips and art stay alive while this Match draws it.
            if (!entry.IsBundled && Workshop.MadeFighterPresentation.TryGet(entry.Identity, out var made))
                _madeFighterLeases.Add(made.Acquire());
            var animationOverride = local && entry.CookedCharacterPackage == null ? _playerAnimConfig : null;
            if (!renderer.Configure(def, entry.BakedAnimation, animationCatalog,
                    rig ?? (local ? _playerModelPrefab : null), out var configurationError, animationOverride, entry.Identity.PackageId))
            {
                return RejectContent($"Renderer configuration failed: {configurationError}");
            }

            renderer.EntityId = entityId;
            renderer.PlayerNumber = entityId is >= 1 and <= 4 ? (int)entityId : 2;
            renderer.SetBlastLines(arena);
            var projectiles = FindFirstObjectByType<ProjectileVFXManager>() ?? gameObject.AddComponent<ProjectileVFXManager>();
            projectiles.SetArena(arena);
            projectiles.RegisterOwner(entityId, animationCatalog, renderer);
            renderer.BindProjectilePresentation(projectiles);
            var feedback = FindFirstObjectByType<CombatFeedback>() ?? gameObject.AddComponent<CombatFeedback>();
            feedback.RegisterRenderer(renderer);
            _timelinePresentations.Register(entityId, renderer, animationCatalog);
            TetherRopes.Register(entityId, renderer, animationCatalog);

            var weaponConfig = entry.CookedCharacterPackage != null
                ? cookedWeaponConfig
                : local && _playerWeaponConfig != null
                    ? _playerWeaponConfig
                    : appearance.LegacyWeapon;
            var weapon = renderer.GetComponent<WeaponAttach>() ?? renderer.gameObject.AddComponent<WeaponAttach>();
            weapon.Init(renderer, weaponConfig);
            Workshop.FighterModelSwap.Track(renderer, entry.Identity.PackageId);
            _weapons[entityId] = weapon;
            _fighters[entityId] = renderer;
            _fighterArena = arena;
            return true;
        }
        protected void PresentTimelineEvents()
        {
            _bonkSpecials.Present(Bridge, _fighters);
            _timelinePresentations.Tick(Bridge.LastTickPresentationEvents, Bridge.GetActiveMove);
            TetherRopes.Present(Bridge, Bridge.LastTickPresentationEvents);
        }

        protected void UnregisterHostPresentation(ulong id) => _timelinePresentations.UnregisterHost(id);

        protected void RegisterHostPresentation(ulong id, Transform root, CharacterAnimationCatalog catalog)
            => _timelinePresentations.RegisterHost(id, root, catalog);

        /// <summary>Online rollback: stop the presentations of events the GameHost ruled out.</summary>
        protected void RetractTimelineEvents(IReadOnlyList<TimelinePresentationEvent> events)
            => _timelinePresentations.Retract(events);

        /// <summary>Arcade retry: the bridge now runs a fresh simulation; end what the old one presented.</summary>
        protected void ResetSimulationPresentation()
        {
            _timelinePresentations.ResetForFreshSimulation();
            _bonkSpecials.Clear();
            _tetherRopes?.Clear();
            _activeSwordOwners.Clear();
            ApplySwordTrailOwners();
            _aimHandler?.ResetPresentation();
            _showCrosshair = false;
        }

        /// <summary>Show sword trails for the simulation's active melee hitboxes (Training, and
        /// the predicted world online), including early removal.</summary>
        protected void UpdateSwordTrailsFromResolver(SpellResolver resolver)
        {
            _activeSwordOwners.Clear();
            if (resolver != null)
                foreach (var hitbox in resolver.GetActiveHitboxes())
                    if (IsSwordHitbox(in hitbox))
                        _activeSwordOwners.Add(hitbox.OwnerId);
            ApplySwordTrailOwners();
        }

        private void ApplySwordTrailOwners()
        {
            foreach (var entry in _weapons)
                if (entry.Value != null)
                    entry.Value.SetHitboxTrailActive(_activeSwordOwners.Contains(entry.Key));
        }

        internal static bool IsSwordHitbox(in Hitbox hitbox)
            => hitbox.Active && hitbox.TracksBone
                && hitbox.SourceEvent.BoneName == "_weapon_hilt"
                && hitbox.SourceEvent.EndBoneName == "_weapon_tip";

        protected void SetupCamera()
        {
            if (_cameraMount == null) return;
            _cameraMount.SetTarget(_playerRenderer.transform);
            _cameraMount.ResetView(_playerRenderer.transform);
            _hudManager?.SetCamera(_cameraMount?.RenderCamera ?? UnityEngine.Camera.main);
            var brain = FindFirstObjectByType<CinemachineBrain>();
            if (brain != null)
                brain.DefaultBlend = new CinemachineBlendDefinition(
                    CinemachineBlendDefinition.Styles.EaseInOut, 0.2f);
        }

        /// <summary>
        /// Instantiate the stage's visual prefab (Resources/Stages/&lt;arena.Name&gt;.prefab)
        /// under a "Stage" root. Gameplay collision comes from the baked .arena.
        /// A Unity mesh mirrors those triangles only for camera obstruction queries.
        /// </summary>
        protected Transform StageVisual { get; private set; }

        protected void SpawnStageVisual(ArenaDefinition arena, bool cameraObstruction = true)
        {
            PresentationFloor.Use(arena.Heightmap);
            CameraObstruction.SeeThroughThinWalls = false;
            var stageRoot = new GameObject("Stage");
            var triangles = arena.CollisionTriangles;
            if (cameraObstruction && triangles != null && triangles.Length > 0)
            {
                var vertices = new Vector3[triangles.Length * 3];
                var indices = new int[triangles.Length * 6];
                for (int i = 0; i < triangles.Length; i++)
                {
                    var triangle = triangles[i];
                    int v = i * 3;
                    vertices[v] = new Vector3(triangle.AX, triangle.AY, triangle.AZ);
                    vertices[v + 1] = new Vector3(triangle.BX, triangle.BY, triangle.BZ);
                    vertices[v + 2] = new Vector3(triangle.CX, triangle.CY, triangle.CZ);
                    // Shared triangles are two-sided; camera queries must be too.
                    int t = i * 6;
                    indices[t] = indices[t + 3] = v;
                    indices[t + 1] = indices[t + 5] = v + 1;
                    indices[t + 2] = indices[t + 4] = v + 2;
                }
                _cameraCollisionMesh = new Mesh
                {
                    name = $"{arena.Name} Camera Collision",
                    indexFormat = UnityEngine.Rendering.IndexFormat.UInt32,
                    vertices = vertices,
                    triangles = indices
                };
                // Excluded from default aim raycasts; cameras explicitly query this layer.
                var collision = new GameObject("Camera Collision") { layer = LayerMask.NameToLayer("Ignore Raycast") };
                collision.transform.SetParent(stageRoot.transform, false);
                collision.AddComponent<MeshCollider>().sharedMesh = _cameraCollisionMesh;
            }
            var prefab = Resources.Load<GameObject>($"Stages/{arena.Name}");
            if (prefab == null)
            {
                Debug.LogWarning($"[{GetType().Name}] No stage visual '{arena.Name}' (missing Resources/Stages/{arena.Name}.prefab) — running collision-only.");
                return;
            }
            var visual = Instantiate(prefab, stageRoot.transform);
            StageVisual = visual.transform;
            StageSightHoles.Adopt(visual);
            // A stage whose art exports the see-through anchor (Hamster Habitat's clear tubes)
            // lets the camera look through its thin walls; every other stage keeps them solid.
            foreach (var child in visual.GetComponentsInChildren<Transform>(true))
                if (child.name == CameraObstruction.SeeThroughMarker)
                    CameraObstruction.SeeThroughThinWalls = true;
            visual.transform.localPosition = Vector3.zero;
            visual.transform.localRotation = Quaternion.identity;
            // A stage whose art command built a "Stage Lights" rig is lit by that rig alone, as in
            // Arena_PvP, which has no lights. Switch off the scene's own directional lights (Arena_Offline's
            // key/fill/rim) so Training and Solo match PvP instead of stacking both and washing out.
            if (visual.transform.Find("Stage Lights") != null)
                foreach (var light in FindObjectsByType<Light>(FindObjectsSortMode.None))
                    if (light.type == LightType.Directional && !light.transform.IsChildOf(visual.transform))
                        light.enabled = false;
        }

        protected bool SetupHUD(CharacterDefinition def, IReadOnlyList<HUDManager.HudPlayer>? extraPlayers = null)
        {
            if (FighterFor(PlayerEntityId) == null) return RejectContent($"HUD player is not bound for entity {PlayerEntityId}.");
            var missing = MatchConfig.Opponents.FirstOrDefault(opp => FighterFor(opp.EntityId) == null);
            if (missing != null) return RejectContent($"HUD opponent is not bound for entity {missing.EntityId}.");
            // One panel per player (local + opponents), sorted by entity ID so
            // panels read P1..PN left to right regardless of who is local (issue #38).
            // extraPlayers: training NPCs (not in MatchConfig.Opponents — that is a
            // PvP-only roster) get a panel the same way, so their damage % shows.
            var players = new List<HUDManager.HudPlayer>(
                MatchConfig.Opponents.Count + 1 + (extraPlayers?.Count ?? 0))
            {
                OnlineHudPlayer(PlayerEntityId, isLocal: true)
            };
            foreach (var opp in MatchConfig.Opponents)
                players.Add(OnlineHudPlayer(opp.EntityId, isLocal: false));
            if (extraPlayers != null)
                players.AddRange(extraPlayers);
            players.Sort((a, b) => a.EntityId.CompareTo(b.EntityId));

            int maxStocks = MatchConfig.Mode is GameMode.Solo or GameMode.PvP
                ? MatchConfig.MaxStocks
                : 0;
            if (MatchConfig.Format.IsSlopball() || MatchConfig.Format.IsCourse() || MatchConfig.Format == MatchFormat.MankiMayhem) maxStocks = 0;
            return SetupHUD(players, maxStocks, PlayerEntityId);
        }

        /// <summary>The HUD over given fight cards; <paramref name="focus"/> is the definition of the card marked local.</summary>
        protected bool SetupHUD(IReadOnlyList<HUDManager.HudPlayer> players, int maxStocks, ulong focusEntityId)
        {
            var focus = FighterFor(focusEntityId);
            if (focus == null) return RejectContent($"HUD focus is not bound for entity {focusEntityId}.");
            foreach (var player in players)
                if (FighterFor(player.EntityId) == null) return RejectContent($"HUD fighter is not bound for entity {player.EntityId}.");
            _hudManager?.Initialize(Bridge.GetState, players, maxStocks);
            _hudManager?.SetFighter(focusEntityId, focus);
            _hudManager?.SetCamera(_cameraMount?.RenderCamera ?? UnityEngine.Camera.main);
            return !_contentRejected;
        }

        /// <summary>
        /// A fight card for one match entity. Online Room matches carry the
        /// Master roster, which names the player and ties their chat identity
        /// to the fighter for speech slips; offline cards keep the fighter name.
        /// </summary>
        protected HUDManager.HudPlayer OnlineHudPlayer(ulong entityId, bool isLocal)
        {
            string label = $"P{entityId}";
            if (MatchConfig.Mode == GameMode.PvP && ClientSession.MatchRoster != null)
                foreach (var member in ClientSession.MatchRoster)
                {
                    if (member.EntityId <= 0 || (ulong)member.EntityId != entityId)
                        continue;
                    string name = string.IsNullOrWhiteSpace(member.Name) ? null : member.Name;
                    string chatId = member.SteamId > 0
                        ? member.SteamId.ToString(System.Globalization.CultureInfo.InvariantCulture)
                        : null;
                    return new HUDManager.HudPlayer(entityId, label, ArtFor(entityId), isLocal, name, chatId, playerNumber: (int)entityId);
                }
            return new HUDManager.HudPlayer(entityId, label, ArtFor(entityId), isLocal, playerNumber: (int)entityId);
        }

        protected void SetupAimHandler(CharacterDefinition def)
        {
            _aimHandler?.Init(_cameraMount, _cameraMount?.RenderCamera,
                _playerRenderer.transform, def.CapsuleHeight, ResolveAimTarget);
            _aimHandler?.BindTargetPresentation(_hudManager?.TargetingRoot);
        }

        private Vector3? ResolveAimTarget(ulong entityId)
            => Bridge.World is { } simulation && simulation.TryGetCombatTargetPosition(entityId, out var position)
                ? new Vector3(position.X, position.Y, position.Z) : null;

        /// <summary>Capture and review tools turn off the fighter indicators for clean shots.</summary>
        protected virtual bool ShowFighterIndicators => true;

        /// <summary>
        /// (Re)build the global ground-shadow indicator (ADR-0018 / issue #127) for every fighter
        /// set up through <see cref="SetupRenderer"/>: floor ring with facing crescent, airborne
        /// drop line and homing-dash lock-on. Runs after <see cref="OnMatchStart"/>; call again
        /// after the fighter roster changes.
        /// </summary>
        protected void RebuildFighterIndicators()
        {
            if (_fighterIndicator != null) Destroy(_fighterIndicator);
            _fighterIndicator = null;
            var renderers = _fighters.Values.Where(r => r != null).ToArray();
            if (!ShowFighterIndicators || renderers.Length == 0) return;
            _fighterIndicator = new GameObject("LockTargetIndicator");
            _fighterIndicator.transform.SetParent(transform, false);
            var indicator = _fighterIndicator.AddComponent<TargetIndicator>();
            indicator.Init(Bridge.GetState, renderers, _fighterArena, _cameraMount?.RenderCamera,
                CampOf, CourseColours.ForEntity);
            _fighterIndicator.AddComponent<QuickDrawBracket>().Init(Bridge.GetState, renderers, FocusEntityId, _fighterArena);
            _fighterIndicator.AddComponent<HomingDashLockOn>().Init(Bridge.GetState, renderers, ResolveAimTarget, _cameraMount?.RenderCamera);
        }

        /// <summary>Drop a fighter whose renderer is being destroyed; rebuild the indicators afterwards.</summary>
        protected void ForgetFighter(ulong entityId)
        {
            _fighters.Remove(entityId);
            _fighterContent.Remove(entityId);
        }


        /// <summary>
        /// Pick the nearest enemy within 20m that is closest to screen center.
        /// Returns entity ID (cast to byte) or 0 if none found.
        /// </summary>
        protected byte PickScreenTarget(PlayerRenderer[] renderers, UnityEngine.Camera cam)
        {
            if (cam == null || renderers == null || renderers.Length == 0 || _playerRenderer == null)
                return 0;

            byte bestId = 0;
            float bestScreenDist = float.MaxValue;
            Vector2 screenCenter = new(cam.pixelWidth * 0.5f, cam.pixelHeight * 0.5f);
            Vector3 playerPos = _playerRenderer.transform.position;

            foreach (var renderer in renderers)
            {
                if (renderer == null || renderer == _playerRenderer || renderer.EntityId == 0)
                    continue;

                Vector3 worldPos = renderer.transform.position;
                Vector3 screenPos3 = cam.WorldToScreenPoint(worldPos);
                if (screenPos3.z < 0) continue;

                float screenDist = Vector2.Distance(new Vector2(screenPos3.x, screenPos3.y), screenCenter);
                float worldDist = Vector3.Distance(playerPos, worldPos);

                if (screenDist < bestScreenDist && worldDist <= 20f)
                {
                    bestScreenDist = screenDist;
                    bestId = (byte)renderer.EntityId;
                }
            }
            return bestId;
        }

        protected virtual void OnGUI()
        {
            if (IsPaused) return; // crosshair hidden behind the pause panel
            if (!_showCrosshair) return;
            float cx = Screen.width * 0.5f;
            float cy = Screen.height * 0.5f;
            if (_crosshairTexture != null)
            {
                float half = _crosshairSize * 0.5f;
                GUI.DrawTexture(new Rect(cx - half, cy - half, _crosshairSize, _crosshairSize), _crosshairTexture);
            }
            else
            {
                var style = new GUIStyle(GUI.skin.label)
                {
                    fontSize = 28,
                    alignment = TextAnchor.MiddleCenter,
                    normal = { textColor = Color.white }
                };
                GUI.Label(new Rect(cx - 20, cy - 20, 40, 40), "+", style);
            }
        }

    }
}
