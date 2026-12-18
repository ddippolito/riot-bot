import unittest
import datetime
from unittest.mock import patch, MagicMock
import sys
import os

# Add the parent directory to the path to make imports work properly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import test utilities and the module to test
from tests.test_utils import BotTestCase
from utils.twitch_api import TwitchAPI

class TestTwitchAPI(BotTestCase):
    def setUp(self):
        # Call the parent setUp to initialize base mocks
        super().setUp()

        # Create the TwitchAPI instance with dummy credentials
        self.twitch_api = TwitchAPI(
            client_id="dummy_client_id",
            client_secret="dummy_client_secret"
        )

        # Pre-set access token for tests
        self.twitch_api.access_token = "dummy_access_token"
        # Set token expiration to future
        self.twitch_api.token_expires_at = datetime.datetime.now() + datetime.timedelta(hours=1)

    @patch('requests.post')
    def test_authentication(self, mock_post):
        """Test that authentication works correctly"""
        # Mock the response from Twitch
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "access_token": "new_dummy_token",
            "expires_in": 14400  # 4 hours in seconds
        }
        mock_post.return_value = mock_response

        # Call the authenticate method
        result = self.twitch_api.authenticate()

        # Check that the method returns True for success
        self.assertTrue(result)
        # Check that the token was updated
        self.assertEqual(self.twitch_api.access_token, "new_dummy_token")
        # Verify post was called with correct parameters
        mock_post.assert_called_once()

    @patch('requests.get')
    def test_get_broadcaster_id(self, mock_get):
        """Test getting broadcaster ID from username"""
        # Mock the response from Twitch
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": [
                {
                    "id": "12345678",
                    "login": "test_streamer",
                    "display_name": "Test_Streamer"
                }
            ]
        }
        mock_get.return_value = mock_response

        # Call the get_broadcaster_id method
        broadcaster_id = self.twitch_api.get_broadcaster_id("test_streamer")

        # Check that the method returns the correct ID
        self.assertEqual(broadcaster_id, "12345678")
        # Verify get was called with correct parameters
        mock_get.assert_called_once()

    def test_format_schedule_uses_gmt_in_winter(self):
        """In winter the UK is on GMT, so 4PM UTC must show as 4pm, not 5pm"""
        mock_schedule = [
            {
                "id": "1234",
                "start_time": "2026-12-17T16:00:00Z",  # Thursday 4PM UTC, winter
                "end_time": "2026-12-17T20:00:00Z",
                "title": "Winter Stream",
                "category": {"name": "ELDEN RING NIGHTREIGN"}
            }
        ]

        formatted_schedule = self.twitch_api.format_schedule_for_discord(mock_schedule)

        self.assertEqual(formatted_schedule["Thursday"]["start"], "4pm")
        self.assertEqual(formatted_schedule["Thursday"]["end"], "8pm")

    def _segment(self, start, end, cancelled_until=None, game="Test Game"):
        """Build a schedule segment shaped like the ones Twitch sends"""
        return {
            "id": start,
            "start_time": start,
            "end_time": end,
            "title": "Test Stream",
            "canceled_until": cancelled_until,
            "category": {"name": game}
        }

    def test_far_cancellation_does_not_hide_this_weeks_stream(self):
        """A Thursday cancelled three weeks away must not remove this week's Thursday"""
        mock_schedule = [
            self._segment("2026-12-17T16:00:00Z", "2026-12-17T20:00:00Z"),
            self._segment("2027-01-07T16:00:00Z", "2027-01-07T20:00:00Z",
                          cancelled_until="2027-01-07T20:00:00Z"),
        ]

        formatted_schedule = self.twitch_api.format_schedule_for_discord(mock_schedule)

        self.assertIn("Thursday", formatted_schedule)
        self.assertEqual(formatted_schedule["Thursday"]["date"], "17 Dec")

    def test_cancelled_stream_this_week_is_not_replaced_by_next_week(self):
        """If the coming Thursday is cancelled, Thursday is left out, not swapped for a later one"""
        mock_schedule = [
            self._segment("2026-12-17T16:00:00Z", "2026-12-17T20:00:00Z",
                          cancelled_until="2026-12-17T20:00:00Z"),
            self._segment("2026-12-18T16:00:00Z", "2026-12-18T20:00:00Z"),
            self._segment("2026-12-24T16:00:00Z", "2026-12-24T20:00:00Z"),
        ]

        formatted_schedule = self.twitch_api.format_schedule_for_discord(mock_schedule)

        self.assertNotIn("Thursday", formatted_schedule)
        self.assertIn("Friday", formatted_schedule)

    @patch('utils.twitch_api.TwitchAPI.get_broadcaster_id')
    @patch('utils.twitch_api.TwitchAPI.get_channel_schedule')
    def test_next_stream_skips_cancelled_stream(self, mock_get_schedule, mock_get_id):
        """/next must not announce a cancelled stream"""
        mock_get_id.return_value = "12345678"
        now = datetime.datetime.now(datetime.timezone.utc)
        fmt = "%Y-%m-%dT%H:%M:%SZ"
        cancelled_start = now + datetime.timedelta(hours=2)
        real_start = now + datetime.timedelta(days=1)
        mock_get_schedule.return_value = [
            self._segment(cancelled_start.strftime(fmt),
                          (cancelled_start + datetime.timedelta(hours=4)).strftime(fmt),
                          cancelled_until=(cancelled_start + datetime.timedelta(hours=4)).strftime(fmt),
                          game="Cancelled Game"),
            self._segment(real_start.strftime(fmt),
                          (real_start + datetime.timedelta(hours=4)).strftime(fmt),
                          game="Real Game"),
        ]

        next_stream, success = self.twitch_api.get_next_stream_with_timestamp("test_streamer")

        self.assertTrue(success)
        self.assertEqual(next_stream["game"], "Real Game")
        self.assertEqual(next_stream["start_time"], real_start.strftime(fmt))

    def test_format_schedule_for_discord(self):
        """Test that schedule formatting works correctly"""
        # Create a mock schedule from Twitch API
        mock_schedule = [
            {
                "id": "1234",
                "start_time": "2025-04-24T16:00:00Z",  # Thursday 4PM UTC
                "end_time": "2025-04-24T20:00:00Z",    # Thursday 8PM UTC
                "title": "Monster Hunter Stream",
                "category": {"name": "Monster Hunter Wilds"}
            },
            {
                "id": "5678",
                "start_time": "2025-04-25T16:00:00Z",  # Friday 4PM UTC
                "end_time": "2025-04-25T20:00:00Z",    # Friday 8PM UTC
                "title": "Darkest Dungeon Stream",
                "category": {"name": "Darkest Dungeon 2"}
            }
        ]

        # Call the format_schedule_for_discord method
        formatted_schedule = self.twitch_api.format_schedule_for_discord(mock_schedule)

        # Check that the schedule was formatted correctly
        self.assertIn("Thursday", formatted_schedule)
        self.assertIn("Friday", formatted_schedule)

        # Check Thursday details
        self.assertEqual(formatted_schedule["Thursday"]["game"], "Monster Hunter Wilds")
        self.assertEqual(formatted_schedule["Thursday"]["start"], "5pm")  # 4PM UTC = 5PM UK time (BST)
        self.assertEqual(formatted_schedule["Thursday"]["end"], "9pm")    # 8PM UTC = 9PM UK time (BST)

        # Check Friday details
        self.assertEqual(formatted_schedule["Friday"]["game"], "Darkest Dungeon 2")
        self.assertEqual(formatted_schedule["Friday"]["start"], "5pm")
        self.assertEqual(formatted_schedule["Friday"]["end"], "9pm")

    @patch('utils.twitch_api.TwitchAPI.get_broadcaster_id')
    @patch('utils.twitch_api.TwitchAPI.get_channel_schedule')
    def test_get_formatted_schedule(self, mock_get_schedule, mock_get_id):
        """Test the combined get_formatted_schedule method"""
        # Mock the get_broadcaster_id to return a valid ID
        mock_get_id.return_value = "12345678"

        # Mock the get_channel_schedule to return our test schedule
        mock_schedule = [
            {
                "id": "1234",
                "start_time": "2025-04-24T16:00:00Z",
                "end_time": "2025-04-24T20:00:00Z",
                "title": "Monster Hunter Stream",
                "category": {"name": "Monster Hunter Wilds"}
            }
        ]
        mock_get_schedule.return_value = mock_schedule

        # Call the get_formatted_schedule method
        formatted_schedule, success = self.twitch_api.get_formatted_schedule("test_streamer")

        # Check that the method returns success
        self.assertTrue(success)
        # Check that the schedule was formatted correctly
        self.assertIn("Thursday", formatted_schedule)
        self.assertEqual(formatted_schedule["Thursday"]["game"], "Monster Hunter Wilds")

    @patch('utils.twitch_api.TwitchAPI.get_broadcaster_id')
    @patch('utils.twitch_api.TwitchAPI.get_channel_schedule')
    def test_get_next_stream_with_timestamp(self, mock_get_schedule, mock_get_id):
        """Test getting next stream with Discord timestamp formatting"""
        # Mock the get_broadcaster_id to return a valid ID
        mock_get_id.return_value = "12345678"

        # Mock the get_channel_schedule to return a future stream
        future_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=2)
        future_time_str = future_time.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        mock_schedule = [
            {
                "id": "1234",
                "start_time": future_time_str,
                "end_time": (future_time + datetime.timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "title": "Test Stream",
                "category": {"name": "Test Game"}
            }
        ]
        mock_get_schedule.return_value = mock_schedule

        # Call the get_next_stream_with_timestamp method
        next_stream, success = self.twitch_api.get_next_stream_with_timestamp("test_streamer")

        # Check that the method returns success
        self.assertTrue(success)
        self.assertIsNotNone(next_stream)
        
        # Check that the stream data contains the expected fields
        self.assertEqual(next_stream["title"], "Test Stream")
        self.assertEqual(next_stream["game"], "Test Game")
        self.assertIn("discord_timestamp", next_stream)
        self.assertIn("discord_timestamp_relative", next_stream)
        self.assertIn("unix_timestamp", next_stream)
        
        # Check that Discord timestamp format is correct
        self.assertTrue(next_stream["discord_timestamp"].startswith("<t:"))
        self.assertTrue(next_stream["discord_timestamp"].endswith(":F>"))
        self.assertTrue(next_stream["discord_timestamp_relative"].startswith("<t:"))
        self.assertTrue(next_stream["discord_timestamp_relative"].endswith(":R>"))

    @patch('utils.twitch_api.TwitchAPI.get_broadcaster_id', return_value=None)
    def test_get_next_stream_with_timestamp_no_streams(self, mock_get_id):
        """Test getting next stream when the channel cannot be found"""
        next_stream, success = self.twitch_api.get_next_stream_with_timestamp("test_user")
        self.assertIsNone(next_stream)
        self.assertFalse(success)

if __name__ == "__main__":
    unittest.main()
