import unittest
from datetime import datetime
from unittest import mock

import py_client.algorithm_interface_test.test_helper.SessionMockFactory as SessionMockFactory
from py_client.aidm import AlgorithmNodeTrackClosure, AlgorithmSectionTrackClosure, AlgorithmTrainPathNodeReference
from py_client.aidm.aidm_conflict import (
    AlgorithmNodeTrackClosureConflict,
    AlgorithmSectionTrackClosureConflict,
    ConflictDetectionArguments,
    ConflictType,
    _AlgorithmOneTrainNodeTrackClosureConflict,
    _AlgorithmOneTrainSectionTrackClosureConflict,
)
from py_client.algorithm_interface import algorithm_interface_factory
from py_client.algorithm_interface_test.test_helper.SessionMockTestBase import get_api_url, SessionMockTestBase


class TestDetectOneTrainPossessionConflicts(unittest.TestCase):
    class DetectConflictsMockSession(SessionMockTestBase):
        def get(self, request, params, json):
            self.__last_body = json
            self.__last_params = params
            self.__last_request = request

            json_string = (
                "["
                "   { \n"
                '       "conflictType": "nodeTrackClosure", \n'
                '       "timeWindow": { \n'
                '           "fromTime": "2005-05-01T04:00:00", \n'
                '           "toTime": "2005-05-01T04:04:00" \n'
                "        }, \n"
                '       "nodeId": 281, \n'
                '       "nodeTrackId": 322, \n'
                '       "nodeTrackClosure": { \n'
                '           "debugString": "nodeTrackClosure", \n'
                '           "nodeId": 281, \n'
                '           "nodeTrackId": 322, \n'
                '           "closureTimeWindow": { \n'
                '               "fromTime": "2005-05-01T03:00:00", \n'
                '               "toTime": "2005-05-01T05:00:00" \n'
                "           } \n"
                "       }, \n"
                '       "affectedTrainPathNode": { \n'
                '           "trainId": 1234, \n'
                '           "trainPathNodeId": 1232 \n'
                "       } \n"
                "    }, \n"
                "   { \n"
                '       "conflictType": "sectionTrackClosure", \n'
                '       "timeWindow": { \n'
                '           "fromTime": "2005-05-01T04:10:00", \n'
                '           "toTime": "2005-05-01T04:14:00" \n'
                "        }, \n"
                '       "sectionTrackId": 723, \n'
                '       "sectionTrackClosure": { \n'
                '           "debugString": "sectionTrackClosure", \n'
                '           "sectionTrackId": 723, \n'
                '           "fromNodeId": 281, \n'
                '           "toNodeId": 282, \n'
                '           "closureTimeWindowFromNode": { \n'
                '               "fromTime": "2005-05-01T03:00:00", \n'
                '               "toTime": "2005-05-01T05:00:00" \n'
                "           }, \n"
                '           "closureTimeWindowToNode": { \n'
                '               "fromTime": "2005-05-01T03:05:00", \n'
                '               "toTime": "2005-05-01T05:05:00" \n'
                "           } \n"
                "       }, \n"
                '       "affectedTrainPathNode": { \n'
                '           "trainId": 1234, \n'
                '           "trainPathNodeId": 1233 \n'
                "       } \n"
                "    } \n"
                "]"
            )

            return SessionMockFactory.create_response_mock(json_string, 200)

    @mock.patch("requests.Session", side_effect=DetectConflictsMockSession)
    def setUp(self, mocked_get_obj):
        self.interface_to_viriato = algorithm_interface_factory.create(get_api_url())

    @mock.patch("requests.Session", side_effect=DetectConflictsMockSession)
    def test_detect_one_train_node_track_closure_conflict_response(self, mocked_get_obj):
        arguments = ConflictDetectionArguments(train_ids=[1234])

        list_of_algorithm_conflicts = self.interface_to_viriato.detect_conflicts(arguments=arguments)

        node_track_closure_conflict = list_of_algorithm_conflicts[0]
        self.assertIsInstance(node_track_closure_conflict, AlgorithmNodeTrackClosureConflict)
        self.assertIsInstance(node_track_closure_conflict, _AlgorithmOneTrainNodeTrackClosureConflict)
        self.assertEqual(node_track_closure_conflict.conflict_type, ConflictType.NodeTrackClosure)
        self.assertEqual(node_track_closure_conflict.time_window.from_time, datetime(year=2005, month=5, day=1, hour=4))
        self.assertEqual(node_track_closure_conflict.node_id, 281)
        self.assertEqual(node_track_closure_conflict.node_track_id, 322)
        self.assertIsInstance(node_track_closure_conflict.node_track_closure, AlgorithmNodeTrackClosure)
        self.assertEqual(node_track_closure_conflict.node_track_closure.node_track_id, 322)
        self.assertEqual(node_track_closure_conflict.node_track_closure.closure_time_window.to_time, datetime(year=2005, month=5, day=1, hour=5))
        self.assertIsInstance(node_track_closure_conflict.affected_train_path_node, AlgorithmTrainPathNodeReference)
        self.assertEqual(node_track_closure_conflict.affected_train_path_node.train_path_node_id, 1232)

    @mock.patch("requests.Session", side_effect=DetectConflictsMockSession)
    def test_detect_one_train_section_track_closure_conflict_response(self, mocked_get_obj):
        arguments = ConflictDetectionArguments(train_ids=[1234])

        list_of_algorithm_conflicts = self.interface_to_viriato.detect_conflicts(arguments=arguments)

        section_track_closure_conflict = list_of_algorithm_conflicts[1]
        self.assertIsInstance(section_track_closure_conflict, AlgorithmSectionTrackClosureConflict)
        self.assertIsInstance(section_track_closure_conflict, _AlgorithmOneTrainSectionTrackClosureConflict)
        self.assertEqual(section_track_closure_conflict.conflict_type, ConflictType.SectionTrackClosure)
        self.assertEqual(section_track_closure_conflict.time_window.from_time, datetime(year=2005, month=5, day=1, hour=4, minute=10))
        self.assertEqual(section_track_closure_conflict.section_track_id, 723)
        self.assertIsInstance(section_track_closure_conflict.section_track_closure, AlgorithmSectionTrackClosure)
        self.assertEqual(section_track_closure_conflict.section_track_closure.from_node_id, 281)
        self.assertEqual(section_track_closure_conflict.section_track_closure.to_node_id, 282)
        self.assertEqual(
            section_track_closure_conflict.section_track_closure.closure_time_window_to_node.from_time,
            datetime(year=2005, month=5, day=1, hour=3, minute=5),
        )
        self.assertIsInstance(section_track_closure_conflict.affected_train_path_node, AlgorithmTrainPathNodeReference)
        self.assertEqual(section_track_closure_conflict.affected_train_path_node.train_path_node_id, 1233)

    @mock.patch("requests.Session", side_effect=DetectConflictsMockSession)
    def tearDown(self, mocked_get_obj) -> None:
        self.interface_to_viriato.__exit__(None, None, None)
