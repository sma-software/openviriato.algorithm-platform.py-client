from __future__ import annotations
from typing import List, Optional, Union
from enum import unique, Enum

from py_client.aidm import AlgorithmTrainPathNodeReference
from py_client.aidm.aidm_time_window_classes import TimeWindow
from py_client.aidm.aidm_track_closure_classes import AlgorithmNodeTrackClosure, AlgorithmSectionTrackClosure


@unique
class ConflictType(Enum):
    Crossing = "crossing"
    InvalidDrivingDirection = "invalidDrivingDirection"
    DrivingDirectionChange = "drivingDirectionChange"
    SimultaneousArrivalSeparationTime = "simultaneousArrivalSeparationTime"
    SameStationTrackSeparationTime = "sameStationTrackSeparationTime"
    SameSectionTrackSeparationTime = "sameSectionTrackSeparationTime"
    IncompatibleStationRoutes = "incompatibleStationRoutes"
    IncompatibleJunctionRoutes = "incompatibleJunctionRoutes"
    HeadwayTime = "headwayTime"
    Overtaking = "overtaking"
    CongestedNode = "congestedNode"
    ImpossibleStationEntryRoute = "impossibleStationEntryRoute"
    ImpossibleStationExitRoute = "impossibleStationExitRoute"
    ImpossibleJunctionRoute = "impossibleJunctionRoute"
    StopInJunction = "stopInJunction"
    NoStationTrackAssigned = "noStationTrackAssigned"
    StationTrackLength = "stationTrackLength"
    PlatformLength = "platformLength"
    LevelTrackCrossingTime = "levelTrackCrossingTime"
    ForbiddenStationTrack = "forbiddenStationTrack"
    NodeTrackClosure = "nodeTrackClosure"
    SectionTrackClosure = "sectionTrackClosure"


@unique
class AlgorithmConflictDetectionEventType(Enum):
    PreviousDeparture = "previousDeparture"
    Arrival = "arrival"
    Departure = "departure"


class _AlgorithmConflict:
    __conflict_type: ConflictType
    __time_window: TimeWindow

    def __init__(self, conflict_type: ConflictType, time_window: TimeWindow):
        self.__conflict_type = conflict_type
        self.__time_window = time_window

    @property
    def conflict_type(self) -> ConflictType:
        return self.__conflict_type

    @property
    def time_window(self) -> TimeWindow:
        return self.__time_window


class _AlgorithmInfrastructureConflict(_AlgorithmConflict):
    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


class _AlgorithmTrainConflict(_AlgorithmConflict):
    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


class AlgorithmSectionTrackConflict(_AlgorithmInfrastructureConflict):
    __section_track_id: int

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, section_track_id: int, **kwargs):
        super().__init__(**kwargs)
        self.__section_track_id = section_track_id

    @property
    def section_track_id(self) -> int:
        return self.__section_track_id


class AlgorithmNodeConflict(_AlgorithmInfrastructureConflict):
    __node_id: int

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, node_id: int, **kwargs):
        super().__init__(**kwargs)
        self.__node_id = node_id

    @property
    def node_id(self) -> int:
        return self.__node_id


class _AlgorithmPossessionConflict(_AlgorithmConflict):
    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


class AlgorithmNodeTrackConflict(AlgorithmNodeConflict):
    __node_track_id: int

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, node_track_id: int, **kwargs):
        super().__init__(**kwargs)
        self.__node_track_id = node_track_id

    @property
    def node_track_id(self) -> int:
        return self.__node_track_id


class AlgorithmNodeTrackClosureConflict(_AlgorithmPossessionConflict, AlgorithmNodeTrackConflict):
    __node_track_closure: AlgorithmNodeTrackClosure

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, node_track_closure: AlgorithmNodeTrackClosure, **kwargs):
        super().__init__(**kwargs)
        self.__node_track_closure = node_track_closure

    @property
    def node_track_closure(self) -> AlgorithmNodeTrackClosure:
        return self.__node_track_closure


class AlgorithmSectionTrackClosureConflict(_AlgorithmPossessionConflict, AlgorithmSectionTrackConflict):
    __section_track_closure: AlgorithmSectionTrackClosure

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, section_track_closure: AlgorithmSectionTrackClosure, **kwargs):
        super().__init__(**kwargs)
        self.__section_track_closure = section_track_closure

    @property
    def section_track_closure(self) -> AlgorithmSectionTrackClosure:
        return self.__section_track_closure


class AlgorithmTwoTrainsConflict(_AlgorithmTrainConflict):
    __causing_train_path_node: AlgorithmTrainPathNodeReference
    __causing_event_type: AlgorithmConflictDetectionEventType
    __affected_train_path_node: AlgorithmTrainPathNodeReference
    __affected_event_type: AlgorithmConflictDetectionEventType

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(
        self,
        causing_train_path_node: AlgorithmTrainPathNodeReference,
        causing_event_type: AlgorithmConflictDetectionEventType,
        affected_train_path_node: AlgorithmTrainPathNodeReference,
        affected_event_type: AlgorithmConflictDetectionEventType,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.__causing_train_path_node = causing_train_path_node
        self.__causing_event_type = causing_event_type
        self.__affected_train_path_node = affected_train_path_node
        self.__affected_event_type = affected_event_type

    @property
    def causing_train_path_node(self):
        return self.__causing_train_path_node

    @property
    def causing_event_type(self):
        return self.__causing_event_type

    @property
    def affected_train_path_node(self):
        return self.__affected_train_path_node

    @property
    def affected_event_type(self):
        return self.__affected_event_type


class AlgorithmOneTrainConflict(_AlgorithmTrainConflict):
    __affected_train_path_node: AlgorithmTrainPathNodeReference

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, affected_train_path_node: AlgorithmTrainPathNodeReference, **kwargs):
        super().__init__(**kwargs)
        self.__affected_train_path_node = affected_train_path_node

    @property
    def affected_train_path_node(self):
        return self.__affected_train_path_node


class AlgorithmMultipleTrainsConflict(_AlgorithmTrainConflict):
    __affected_train_path_nodes: List[AlgorithmTrainPathNodeReference]

    # **kwargs is needed because operator ** cannot deal with double interheritance otherwise (as needed by json2Aidm conversion)
    def __init__(self, affected_train_path_nodes: List[AlgorithmTrainPathNodeReference], **kwargs):
        super().__init__(**kwargs)
        self.__affected_train_path_nodes = affected_train_path_nodes

    @property
    def affected_train_path_nodes(self) -> List[AlgorithmTrainPathNodeReference]:
        return self.__affected_train_path_nodes


class _AlgorithmTwoTrainsSectionTrackConflict(AlgorithmTwoTrainsConflict, AlgorithmSectionTrackConflict):
    def __init__(
        self,
        conflict_type: ConflictType,
        time_window: TimeWindow,
        section_track_id: int,
        causing_train_path_node: AlgorithmTrainPathNodeReference,
        causing_event_type: AlgorithmConflictDetectionEventType,
        affected_train_path_node: AlgorithmTrainPathNodeReference,
        affected_event_type: AlgorithmConflictDetectionEventType,
    ):
        super().__init__(
            conflict_type=conflict_type,
            time_window=time_window,
            section_track_id=section_track_id,
            causing_train_path_node=causing_train_path_node,
            causing_event_type=causing_event_type,
            affected_train_path_node=affected_train_path_node,
            affected_event_type=affected_event_type,
        )


class _AlgorithmOneTrainSectionTrackConflict(AlgorithmOneTrainConflict, AlgorithmSectionTrackConflict):
    def __init__(self, conflict_type: ConflictType, time_window: TimeWindow, section_track_id: int, affected_train_path_node: AlgorithmTrainPathNodeReference):
        super().__init__(
            conflict_type=conflict_type, time_window=time_window, section_track_id=section_track_id, affected_train_path_node=affected_train_path_node
        )


class _AlgorithmOneTrainNodeConflict(AlgorithmOneTrainConflict, AlgorithmNodeConflict):
    def __init__(self, conflict_type: ConflictType, time_window: TimeWindow, node_id: int, affected_train_path_node: AlgorithmTrainPathNodeReference):
        super().__init__(conflict_type=conflict_type, time_window=time_window, affected_train_path_node=affected_train_path_node, node_id=node_id)


class _AlgorithmTwoTrainsNodeConflict(AlgorithmTwoTrainsConflict, AlgorithmNodeConflict):
    def __init__(
        self,
        conflict_type: ConflictType,
        time_window: TimeWindow,
        node_id: int,
        causing_train_path_node: AlgorithmTrainPathNodeReference,
        causing_event_type: AlgorithmConflictDetectionEventType,
        affected_train_path_node: AlgorithmTrainPathNodeReference,
        affected_event_type: AlgorithmConflictDetectionEventType,
    ):
        super().__init__(
            conflict_type=conflict_type,
            time_window=time_window,
            causing_train_path_node=causing_train_path_node,
            causing_event_type=causing_event_type,
            affected_train_path_node=affected_train_path_node,
            affected_event_type=affected_event_type,
            node_id=node_id,
        )


class _AlgorithmMultipleTrainsNodeConflict(AlgorithmMultipleTrainsConflict, AlgorithmNodeConflict):
    def __init__(self, conflict_type: ConflictType, time_window: TimeWindow, affected_train_path_nodes: List[AlgorithmTrainPathNodeReference], node_id: int):
        super().__init__(conflict_type=conflict_type, time_window=time_window, affected_train_path_nodes=affected_train_path_nodes, node_id=node_id)


class _AlgorithmOneTrainNodeTrackClosureConflict(AlgorithmOneTrainConflict, AlgorithmNodeTrackClosureConflict):
    def __init__(
        self,
        conflict_type: ConflictType,
        time_window: TimeWindow,
        node_id: int,
        node_track_id: int,
        node_track_closure: AlgorithmNodeTrackClosure,
        affected_train_path_node: AlgorithmTrainPathNodeReference,
    ):
        super().__init__(
            conflict_type=conflict_type,
            time_window=time_window,
            node_id=node_id,
            node_track_id=node_track_id,
            node_track_closure=node_track_closure,
            affected_train_path_node=affected_train_path_node,
        )


class _AlgorithmOneTrainSectionTrackClosureConflict(AlgorithmOneTrainConflict, AlgorithmSectionTrackClosureConflict):
    def __init__(
        self,
        conflict_type: ConflictType,
        time_window: TimeWindow,
        section_track_id: int,
        section_track_closure: AlgorithmSectionTrackClosure,
        affected_train_path_node: AlgorithmTrainPathNodeReference,
    ):
        super().__init__(
            conflict_type=conflict_type,
            time_window=time_window,
            section_track_id=section_track_id,
            section_track_closure=section_track_closure,
            affected_train_path_node=affected_train_path_node,
        )


AlgorithmConflict = Union[
    AlgorithmTwoTrainsConflict,
    AlgorithmOneTrainConflict,
    AlgorithmMultipleTrainsConflict,
    AlgorithmSectionTrackConflict,
    AlgorithmNodeConflict,
    AlgorithmNodeTrackClosureConflict,
    AlgorithmSectionTrackClosureConflict,
]


class ConflictDetectionArguments:
    __filter_conflict_types: List[ConflictType]
    __filter_node_ids: List[int]
    __filter_section_track_ids: List[int]
    __filter_train_id: Optional[int]
    __filter_time_window: TimeWindow
    __train_ids: List[int]

    def __init__(
        self,
        train_ids: List[int],
        filter_time_window: TimeWindow = None,
        filter_conflict_types: List[ConflictType] = None,
        filter_node_ids: List[int] = None,
        filter_section_track_ids: List[int] = None,
        filter_train_id: int = None,
    ):
        self.__train_ids = train_ids
        self.__filter_time_window = filter_time_window
        self.__filter_conflict_types = filter_conflict_types
        self.__filter_node_ids = filter_node_ids
        self.__filter_section_track_ids = filter_section_track_ids
        self.__filter_train_id = filter_train_id

    def with_type_filter(self, filter_conflict_types: List[ConflictType]) -> ConflictDetectionArguments:
        self.__filter_conflict_types = filter_conflict_types
        return self

    def with_location_filter(self, filter_node_ids: List[int], filter_section_track_ids: List[int]) -> ConflictDetectionArguments:
        self.__filter_node_ids = filter_node_ids
        self.__filter_section_track_ids = filter_section_track_ids
        return self

    def with_train_filter(self, filter_train_id: Optional[int]) -> ConflictDetectionArguments:
        self.__filter_train_id = filter_train_id
        return self

    def with_time_filter(self, time_window: TimeWindow) -> ConflictDetectionArguments:
        self.__filter_time_window = time_window
        return self

    @property
    def filter_conflict_types(self) -> List[ConflictType]:
        return self.__filter_conflict_types

    @property
    def filter_node_ids(self) -> List[int]:
        return self.__filter_node_ids

    @property
    def filter_section_track_ids(self) -> List[int]:
        return self.__filter_section_track_ids

    @property
    def filter_train_id(self) -> Optional[int]:
        return self.__filter_train_id

    @property
    def filter_time_window(self) -> TimeWindow:
        return self.__filter_time_window

    @property
    def train_ids(self) -> List[int]:
        return self.__train_ids
