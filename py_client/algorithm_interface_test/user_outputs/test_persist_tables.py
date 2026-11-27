import unittest
from unittest import mock

import py_client.algorithm_interface_test.test_helper.SessionMockFactory as SessionMockFactory
from py_client.algorithm_interface import algorithm_interface_factory
from py_client.algorithm_interface_test.test_helper.SessionMockTestBase import get_api_url, SessionMockTestBase


class TestPersistTables(unittest.TestCase):
    class PersistTablesTestMockSession(SessionMockTestBase):
        def post(self, request, json):
            self.__last_body = json
            self.__last_request = request

            return SessionMockFactory.create_response_mock("", 200)

    @mock.patch("requests.Session", side_effect=PersistTablesTestMockSession)
    def setUp(self, mocked_get_obj):
        self.interface_to_viriato = algorithm_interface_factory.create(get_api_url())

    @mock.patch("requests.Session", side_effect=PersistTablesTestMockSession)
    def test_persist_tables_request(self, mocked_get_obj):
        file_name = "C:/reports/algorithm_report.xlsx"

        self.interface_to_viriato.persist_tables(file_name=file_name)

        session_obj = self.interface_to_viriato._AlgorithmInterface__communication_layer.currentSession
        self.assertEqual(session_obj._PersistTablesTestMockSession__last_request, get_api_url() + "/user-outputs/tables:persist")
        self.assertDictEqual(session_obj._PersistTablesTestMockSession__last_body, dict(fileName=file_name))

    @mock.patch("requests.Session", side_effect=PersistTablesTestMockSession)
    def test_persist_tables_response(self, mocked_get_obj):
        none_response = self.interface_to_viriato.persist_tables(file_name="C:/reports/algorithm_report.xlsx")

        self.assertIsNone(none_response)

    @mock.patch("requests.Session", side_effect=PersistTablesTestMockSession)
    def tearDown(self, mocked_get_obj) -> None:
        self.interface_to_viriato.__exit__(None, None, None)
