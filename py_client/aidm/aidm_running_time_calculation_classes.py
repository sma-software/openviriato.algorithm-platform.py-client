from enum import Enum, unique
from typing import List, Optional
from py_client.aidm.aidm_update_classes import UpdateTimesTrain


@unique
class RunningTimeCalculationStatus(Enum):
    error = "error"
    ok = "ok"


class RunningTimeCalculationResult:
    __message: Optional[str]
    __update_times_trains: List[UpdateTimesTrain]
    __status: RunningTimeCalculationStatus

    def __init__(self, message: str, update_times_trains: List[UpdateTimesTrain], status: RunningTimeCalculationStatus):
        self.__message = message
        self.__update_times_trains = update_times_trains
        self.__status = status

    @property
    def message(self) -> str:
        return self.__message

    @property
    def status(self) -> RunningTimeCalculationStatus:
        return self.__status

    @property
    def update_times_trains(self) -> List[UpdateTimesTrain]:
        return self.__update_times_trains
