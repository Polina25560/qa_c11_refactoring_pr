import pytest
import requests
from unittest.mock import Mock, patch

from api_client import CourierAPIClient
from models import CourierModel


@pytest.fixture(scope="session")
def client():
    return CourierAPIClient(
        base_url="http://127.0.0.1:5001/api",
        auth_token="test_token_123",
    )


@pytest.fixture
def new_courier_data():
    return {
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": "+79997654321",
    }


@pytest.mark.usefixtures("fake_server")
class TestCourierClient:
    def test_get_courier_by_id(self, client):
        courier = client.get_courier_by_id(1)
        validated = CourierModel(**courier)

        assert validated.id == 1
        assert validated.first_name == "Иван"

    def test_create_courier(self, client, new_courier_data):
        courier = client.create_courier(new_courier_data)
        assert courier["id"]
        assert courier["first_name"] == "Мария"

    @patch("api_client.requests.patch")
    def test_update_courier(self, mock_patch, client):
        mock_response = Mock()
        mock_response.json.return_value = {
            "id": 123,
            "first_name": "Анна",
            "phone": "+79990000000",
        }
        mock_response.raise_for_status.return_value = None
        mock_patch.return_value = mock_response

        updated = client.update_courier(123, {"first_name": "Анна"})

        mock_patch.assert_called_once_with(
            "http://127.0.0.1:5001/api/couriers/123",
            headers={
                "Authorization": "Bearer test_token_123",
                "Content-Type": "application/json",
            },
            json={"first_name": "Анна"},
        )
        assert updated["first_name"] == "Анна"

    def test_delete_courier(self, client, new_courier_data):
        courier = client.create_courier(new_courier_data)
        courier_id = courier["id"]

        result = client.delete_courier(courier_id)
        assert result == {"status": "deleted"}

        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(courier_id)

    def test_get_nonexistent_courier_raises(self, client):
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(99999)

    def test_create_courier_without_first_name_raises(self, client):
        with pytest.raises(requests.exceptions.HTTPError):
            client.create_courier({"last_name": "Петров"})

    def test_update_nonexistent_courier_raises(self, client):
        with pytest.raises(requests.exceptions.HTTPError):
            client.update_courier(99999, {"first_name": "Анна"})