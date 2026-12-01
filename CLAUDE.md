# algorithmplatform.pyclient

Python REST client for the Algorithm Platform (Viriato) API.

## Project layout

```
py_client/
  aidm/                        # Domain model classes (AIDM = Algorithm Interface Data Model)
  algorithm_interface/         # AlgorithmInterface façade + helpers
  communication/               # HTTP layer
  conversion/                  # JSON ↔ AIDM conversion pipeline
  *_test/                      # Unit tests mirroring each package
walkthroughs/                  # Runnable example algorithms
jenkins/                       # Build & release scripts
```

## Running tests

No pytest — use `unittest` directly:

```
"C:/Workspace/PyClient/.venv/Scripts/python.exe" -m unittest <module.path.TestClass> -v
```

Virtual environment: `C:/Workspace/PyClient/.venv` (not `testing_venv`, which does not exist locally).

## Code formatting

Black with line length 160:

```
"C:/Workspace/PyClient/.venv/Scripts/python.exe" -m black --line-length 160 <file(s)>
```

Line length is defined in `jenkins/release_build_classes.py` as `FORMATTING_LINE_LENGTH = 160`.

## Regenerating the walkthroughs

`walkthroughs/*/dist/*.md` is **generated** — never edit it by hand. Each walkthrough is written in
`walkthroughs/<name>/md_source/<name>.src.md`, which references the real Python sources under
`walkthroughs/<name>/py/` (and `py_client/` itself) instead of copying them. The generator resolves
those references into code listings and deep links:

```
"C:/Workspace/PyClient/.venv/Scripts/python.exe" jenkins/resolve_code_references_in_markdown.py -r . -o walkthroughs
```

`-r` is the relative path to the py_client repository root, `-o` the markdown output root. Run it
from the repository root; it processes every `*.src.md` found under `walkthroughs/` and also rewrites
each `walkthroughs/<name>/README.md`. The `SyntaxWarning: invalid escape sequence` messages it prints
are pre-existing and harmless.

The markers used in a `.src.md` are:

| Marker | Produces |
| --- | --- |
| `@Import(<path from repo root>,<reference name>,<caption>)` | a fenced code block plus a caption linking to the source lines |
| `@ImportInlineShort(<path>,<method name>)` | an inline link labelled `method_name(...)` |
| `@ImportInlineLong(<path>,<method name>)` | an inline link showing the full signature |
| `@py_client_root`, `@py_source`, `@config`, `@images`, `@walkthroughs` | relative paths from the `dist` directory |

A code block is pulled from the Python file by a comment marker `# @<reference name>[<start>:<end>]`
placed directly above the block; the slice is applied to the block's lines.

**Every change to a line number in `py_client/algorithm_interface/algorithm_interface.py` (or any
other referenced file) makes the generated walkthroughs stale**, because the deep links carry
`#L<start>-L<end>`. So whenever a commit inserts or removes lines in a referenced file, regenerate
and commit `walkthroughs/*/dist/*.md` as well.

## Updating dependencies

"Update the dependencies" always means **every pin in the whole workspace**, both repos, without asking first:

| File | What it pins |
| --- | --- |
| `py_client/py_client_requirements.txt` | runtime dependencies of the client |
| `py_client/py_client_unit_tests_requirements.txt` | test and formatting dependencies |
| `jenkins/release_build_requirements.txt` | Jenkins build environment |
| `jenkins/release_build_classes.py` | `wheel~=…` inside `COMMAND_INSTALL_WHEEL_PACKAGE_FOR_PYTHON_ENVIRONMENT_RELEASE_PACKING` |
| `../algorithmplatform.pyclient.endtoendtesttool/end_to_end_tests_tool/end_to_end_test_tool_requirements.txt` | end-to-end test tool |
| `../algorithmplatform.pyclient.endtoendtesttool/end_to_end_tests_tool/end_to_end_test_tool_unit_tests_requirements.txt` | unit tests of the end-to-end test tool |

Procedure:

1. Read the latest release of each package from PyPI: `curl -s https://pypi.org/pypi/<package>/json`
2. Raise every pin that is behind to that version, keeping the `~=` form and the files' missing trailing newline; leave packages that are already current untouched.
3. Install the new pins into `C:/Workspace/PyClient/.venv`.
4. Verify: the black check (`-m black py_client --check --line-length 160`), the unit tests covering the bumped libraries, and — whenever `setuptools` or `wheel` moved — a real wheel build through `jenkins/packaging/create_release_package.py` in a throwaway venv, deleting the `build/` and `*.egg-info/` directories it leaves behind.
5. Commit in each repo separately with the same issue key and the message `VPLAT-xxxxx: Upgraded requirements.`

---

## Routing edge class hierarchy

The routing edge types are split into **Request** types (sent to the API) and **Response** types (received from the API). Both live in `py_client/aidm/aidm_routing_edge_classes.py`.

### Request types (outbound)

Used as method parameters when calling the API (e.g. `get_separation_time_in_station_for_routes`).

```
_RoutingEdgeRequest
├── _IncomingRoutingEdgeRequest
│   ├── IncomingRoutingEdgeRequest          type string: "incoming"
│   └── IncomingNodeTrackRoutingEdgeRequest type string: "incomingNodeTrack"
├── _OutgoingRoutingEdgeRequest
│   ├── OutgoingRoutingEdgeRequest          type string: "outgoing"
│   └── OutgoingNodeTrackRoutingEdgeRequest type string: "outgoingNodeTrack"
└── CrossingRoutingEdgeRequest              type string: "crossing"
```

### Response types (inbound)

Returned by routing edge query methods (`get_incoming_routing_edges`, etc.).

```
_RoutingEdgeResponse
├── IncomingNodeTrackRoutingEdgeResponse    type string: "incomingNodeTrack"
├── OutgoingNodeTrackRoutingEdgeResponse    type string: "outgoingNodeTrack"
└── CrossingRoutingEdgeResponse             type string: "crossing"
```

Note: `IncomingRoutingEdgeResponse` and `OutgoingRoutingEdgeResponse` do **not** exist — the API only returns node-track variants as Response types.

### RoutingEdgeSide enum

```python
class RoutingEdgeSide(Enum):
    A = "a"
    B = "b"
```

Values are the lowercase strings `"a"` / `"b"` (matching the JSON wire format).

---

## JSON ↔ AIDM conversion pipeline

### Inbound (JSON → Python): `py_client/conversion/json_to_aidm_converter.py`

`JsonToAidmConverter` runs a chain of processors in order:
`ListProcessor → SingleAttributeProcessor → OptionalProcessor → DatetimeProcessor → TimedeltaProcessor → EnumProcessor → PolymorphicClassesProcessor → ConflictProcessor → PrimitiveProcessor → GeneralAidmObjectProcessor`

**`PolymorphicClassesProcessor`** handles all polymorphic base types. When extending the routing edge hierarchy, both lists must be kept in sync:

- `types_to_process`: the abstract base(s) that trigger this processor  
  → currently includes `_RoutingEdgeRequest` and `_RoutingEdgeResponse`
- `aidm_types_to_create`: all concrete leaf classes the processor may instantiate  
  → currently includes all 5 Request types + 3 Response types

The type dispatch uses `convert_to_snake_case(ClassName)` substring-matching against the JSON `"type"` field (converted to snake_case). Example: JSON `"incomingNodeTrack"` → snake `"incoming_node_track"` → found in `"incoming_node_track_routing_edge_request"`. Disambiguation between multiple substring matches falls back to constructor argument matching.

**`GeneralAidmObjectProcessor`** handles all other concrete AIDM types via `get_type_hints()` + Python name mangling (`__attr` → strip class prefix). Fields are converted from camelCase JSON to snake_case automatically.

### Outbound (Python → JSON): `py_client/conversion/aidm_to_json_post_processor.py`

`AIDMToJSONPostProcessorChain` adds the `"type"` discriminator field that the serializer omits by default. Two processors cover routing edges:

- `RoutingEdgeRequestPostProcessor` — handles all 5 Request types
- `RoutingEdgeResponseProcessor` — handles all 3 Response types

**When adding a new routing edge subtype, update all four of the above locations.**

---

## Checklist when adding / renaming AIDM types

1. Define the class in `py_client/aidm/aidm_routing_edge_classes.py`
2. Export it from `py_client/aidm/__init__.py` if needed
3. Register it in `PolymorphicClassesProcessor.aidm_types_to_create` (and `types_to_process` for new base types)
4. Add a processor (or extend an existing one) in `aidm_to_json_post_processor.py`
5. Update `algorithm_interface.py` parameter/return type annotations
6. Update `_algorithm_interface_helpers.py` if routing edge query helpers are involved
7. Update the corresponding unit tests in `conversion_test/` and `algorithm_interface_test/`
8. Update py_calls JSON files in the end-to-end test tool (see that project's CLAUDE.md)
9. Run a project-wide grep for the old type name to catch stragglers:
   ```
   grep -r "OldTypeName" py_client/
   ```

---

## The C# API documentation (`../ApiDocWithTool/_site`)

The authoritative description of the Algorithm Platform API is a docfx site at
`C:/Workspace/PyClient/ApiDocWithTool/_site`. It documents the **C# client**; the py_client is the
Python port of the same API, so every type and method there has to be translated, never copied.

### Where to look

| Question | File |
| --- | --- |
| Which methods exist, with signatures and doc comments | `api/SMA.AlgorithmPlatform.AlgorithmInterface.IAlgorithmInterface.html` |
| Which AIDM types exist, with their properties | `api/SMA.AlgorithmPlatform.AlgorithmInterface.AIDM.<Type>.html` (interfaces `I…`) and `api/SMA.AlgorithmPlatform.CSharpClient.AIDM.<Type>.html` (concrete request types) |
| **URL + JSON wire format** — what py_client actually needs | `articles/Rest/REST_Interface.html` (endpoint ↔ method table) and `articles/Rest/REST_Examples.html` (request/response bodies) |
| MoD endpoints (not in `REST_Interface.html`) | `articles/WorkingWithAlgoPlatform/AlgoPlatform_and_MoD.html` |
| Conflict class hierarchy and which `ConflictType` maps to which dimensions | `articles/DataModel/Conflicts.html` |
| Train simulation incl. forecast | `articles/WorkingWithAlgoPlatform/Train_Simulation.html` |

The C# interface page lists methods the endpoint table of `REST_Interface.html` does not (MoD,
`PersistTables`). **That table is not the only endpoint source.** `REST_Examples.html` documents
calls it omits — `PUT /user-outputs/tables:persist` appears there and nowhere else. So before
concluding that a method has no documented endpoint, grep the whole `_site` for the method name and
for a plausible URL fragment:

```
grep -rli "tables:persist" .
```

Only when that search comes up empty, ask instead of guessing the URL. **Never fall back to the
py_client's own implementation as the source of a URL, an HTTP verb or a body key** — it is the
thing being checked, so using it as the reference turns a client bug into a confirmed fact.

### Reading the HTML

`python` is not available here; strip the markup with `perl` and keep the text:

```
perl -0777 -pe 's/<[^>]+>/|/g; s/&lt;/</g; s/&gt;/>/g; s/&amp;/&/g; s/&quot;/"/g; s/&nbsp;/ /g' <file>.html | tr '|' '\n' | grep -v '^\s*$'
```

For the API pages use `s/<[^>]+>//g` (no `|`) instead — docfx puts each declaration on one line, so
method signatures survive intact. The method list of `IAlgorithmInterface` is every line matching
`^  [A-Z][A-Za-z0-9]*\(` after the line `Methods`. Property declarations are the lines ending in
`{ get; }`; enum members the lines `Name = <int>`.

### Translating C# to Python

| C# | Python |
| --- | --- |
| `IFooBar` (interface) / `FooBar` (concrete) | one class `FooBar` |
| abstract base with no instances of its own | `_FooBar` (leading underscore), registered in `PolymorphicClassesProcessor.types_to_process` |
| `long`, `int` | `int` |
| `Duration` | `timedelta` |
| `LocalDateTime` | `datetime` |
| `IImmutableList<T>` | `List[T]` |
| `T?` / `Nullable<T>` | `Optional[T]` |
| `FooID` | `foo_id` |
| enum member `FooBar = 3` | `FooBar = "fooBar"` — the **JSON string**, not the C# integer. Take the exact casing from a REST example; the doc's integers are irrelevant to the wire format. |
| optional C# parameter (`Duration? x = null`) | still a required Python parameter — see the global rule against default values |

**Body key names are copied verbatim from `REST_Examples.html`, never derived from the C#
parameter name.** The C# signature says `fileName`, the wire format is `filename` — the conversion
from snake_case to camelCase that `py_client` applies elsewhere does not hold for every key, so a
key that was never read off a REST example is a guess.

Attribute storage follows the existing files: `__name`-mangled private attributes with a type
annotation at class level (`get_type_hints` + name mangling is what
`GeneralAidmObjectProcessor` relies on) and a read-only `@property` per attribute.

### Delta found on 2026-11-27 (doc vs. py_client, VPLAT-14419)

Recorded so the next comparison starts from here rather than from scratch. Everything below except
MoD was ported on that day.

- **Train simulation forecast** (ported) — `start_train_simulation_forecast`
  (`PUT /services/trains/simulations/forecast`) and `end_train_simulation_forecast` (`DELETE` on the
  same URL), with `AlgorithmTrainSimulationForecastArguments`. The realize/postpone/replace-by-stop
  and the four `update-*-track` event methods return
  `AlgorithmTrainSimulationRealizationForecastWithEventsDelayedBySimulation`, i.e. the response
  gained an `eventsDelayedBySimulation` array (`eventId`, `addedForecastDelay`, `delayReason`,
  `conflictType`, `originalEventId`). `get_next_train_simulation_event` still returns the plain
  forecast. Because that array is a required constructor argument, these seven methods need a
  server that already sends it; Viriato 8.57.39 does not.
- **Conflicts** (ported) — `ConflictType.NodeTrackClosure` / `.SectionTrackClosure`, the possession
  dimension (`_AlgorithmPossessionConflict`, `AlgorithmNodeTrackClosureConflict`,
  `AlgorithmSectionTrackClosureConflict`, `AlgorithmNodeTrackConflict`) and the two instantiable
  `_AlgorithmOneTrain*ClosureConflict` classes registered in `ConflictTypeMappingLookup`.
- **Running time calculation** (ported) — `CalculateRunningTimes` takes an `IImmutableList<long> trainIDs`, not a single ID: `calculate_running_times(train_ids)` is a `GET` on `services/trains:calculate-running-times` with the body `{"trainIds": [...]}`, and `RunningTimeCalculationResult.update_times_trains` is a list. Found on 2026-11-27 while adapting the end to end test tool, after the rest of this delta had been ported.
- **Tables** (ported) — `TableDoubleCell` with `TableCellDataType.double`,
  `TableAlgorithmTrainNumberCell`, and `TableLocalDateTimeCell.value` corrected from `timedelta` to
  `datetime`.
- **`persist_tables(file_name)`** (ported, but the wire format in `algorithm_interface.py` is still
  wrong) — `REST_Examples.html` documents `PUT /user-outputs/tables:persist` with the body
  `{"filename": …}`: lower-case `n`, unlike every other body key in this API. The earlier note here
  claiming that no endpoint was documented anywhere was false — it was simply not in
  `REST_Interface.html` — and it produced `POST` with `{"fileName": …}` in the py_client. The call
  json of the end to end test was repaired by hand to `PUT` / `filename` on 2026-12-01; the
  py_client method still sends `POST` with `fileName` and has to be corrected.
- **Microscopy on Demand — deliberately not ported.** `GetMicroscopicRoutesForNode`,
  `GetMicroscopicRoutesForTrain`, `UpdateMicroscopicRoutesOnTrain`, `CalculateTrainOccupations` and
  their ~15 AIDM types stay out of the py_client (decision of 2026-11-27). Do not add them unless
  asked. Their endpoints (`/services/mod/…`) are moreover documented inconsistently: the overview
  table and the example section of `AlgoPlatform_and_MoD.html` disagree on both
  `:calculate-train-occupations` and `:update-microscopic-routes`.

### Checking the delta again later

Comparing by hand does not scale; generate both sides and diff:

1. method names from the interface page (see above) against
   `grep -E '^\s{4}def ' py_client/algorithm_interface/algorithm_interface.py`;
2. type names from `ls api/*.AIDM.*.html` (strip the `I` prefix) against `grep -r` in `py_client/aidm/`;
3. per-type properties from the `{ get; }` lines against the class-level annotations.

py_client carries a few methods the C# interface does not (`get_directed_section_tracks`,
`get_neighbor_nodes`, `get_headway_time_for_train_path_nodes*`,
`get_assignable_station_tracks_on_train_path_node`, `get_enum_algorithm_parameter`). These are
Python-only or legacy and are **not** a sign that the doc is out of date.
