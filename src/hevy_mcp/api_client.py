"""Hevy API client for making requests to the Hevy API."""

import asyncio
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

import httpx

from .config import HevyConfig
from .errors import (
    AuthenticationError,
    RateLimitError,
    NotFoundError,
    NetworkError,
    HevyAPIError,
)

logger = logging.getLogger(__name__)

# Test API key that triggers mock data mode
TEST_API_KEY = "TEST_KEY"


class HevyAPIClient:
    """Client for interacting with the Hevy API."""
    
    def __init__(self, config: HevyConfig):
        """Initialize the Hevy API client.
        
        Args:
            config: Configuration object containing API key and settings.
        """
        self.config = config
        self.client = httpx.AsyncClient(
            base_url=config.api_base_url,
            timeout=config.request_timeout,
        )
        self.is_test_mode = config.api_key == TEST_API_KEY
        
        if self.is_test_mode:
            logger.info("Running in TEST MODE with mock data")
    
    def _get_mock_data(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate mock data for testing purposes.
        
        Args:
            endpoint: API endpoint path
            params: Optional query parameters
            
        Returns:
            Mock data dictionary
            
        Raises:
            NotFoundError: For invalid IDs in test mode
        """
        params = params or {}
        
        # Mock workout history
        if endpoint == "/v1/workouts":
            page = params.get("page", 1)
            page_size = params.get("pageSize", 10)
            
            mock_workouts = []
            for i in range(page_size):
                workout_num = (page - 1) * page_size + i + 1
                start_time = (datetime.now() - timedelta(days=workout_num)).isoformat() + "Z"
                end_time = (datetime.now() - timedelta(days=workout_num, hours=-1)).isoformat() + "Z"
                created_time = (datetime.now() - timedelta(days=workout_num + 1)).isoformat() + "Z"
                
                mock_workouts.append({
                    "id": f"workout_{workout_num}",
                    "title": f"Mock Workout {workout_num}",
                    "description": f"Test workout description {workout_num}",
                    "start_time": start_time,
                    "end_time": end_time,
                    "updated_at": end_time,
                    "created_at": created_time,
                    "exercises": [
                        {
                            "index": 0,
                            "title": "Bench Press",
                            "exercise_template_id": "template_1",
                            "sets": [
                                {"index": 0, "type": "normal", "weight_kg": 80.0, "reps": 10}
                            ]
                        }
                    ]
                })
            
            return {
                "workouts": mock_workouts,
                "page": page,
                "page_count": 5
            }
        
        # Mock workout by ID
        if endpoint.startswith("/v1/workouts/") and endpoint != "/v1/workouts/count":
            workout_id = endpoint.split("/")[-1]
            if workout_id.startswith("invalid") or workout_id.startswith("nonexistent"):
                raise NotFoundError(f"Workout not found: {workout_id}")
            
            start_time = datetime.now().isoformat() + "Z"
            end_time = (datetime.now() + timedelta(hours=1)).isoformat() + "Z"
            created_time = (datetime.now() - timedelta(days=1)).isoformat() + "Z"
            
            return {
                "id": workout_id,
                "title": f"Mock Workout Details",
                "description": "Detailed test workout",
                "start_time": start_time,
                "end_time": end_time,
                "updated_at": end_time,
                "created_at": created_time,
                "routine_id": "routine_1",
                "exercises": [
                    {
                        "index": 0,
                        "title": "Bench Press",
                        "exercise_template_id": "template_1",
                        "notes": "Focus on form",
                        "supersets_id": None,
                        "sets": [
                            {"index": 0, "type": "warmup", "weight_kg": 60.0, "reps": 10},
                            {"index": 1, "type": "normal", "weight_kg": 80.0, "reps": 8},
                            {"index": 2, "type": "normal", "weight_kg": 85.0, "reps": 6},
                        ]
                    },
                    {
                        "index": 1,
                        "title": "Squat",
                        "exercise_template_id": "template_2",
                        "notes": None,
                        "supersets_id": None,
                        "sets": [
                            {"index": 0, "type": "normal", "weight_kg": 100.0, "reps": 10},
                            {"index": 1, "type": "normal", "weight_kg": 110.0, "reps": 8},
                        ]
                    }
                ]
            }
        
        # Mock workout count
        if endpoint == "/v1/workouts/count":
            return {"workout_count": 42}
        
        # Mock exercise templates
        if endpoint == "/v1/exercise_templates":
            page = params.get("page", 1)
            page_size = params.get("pageSize", 100)
            
            mock_templates = []
            exercises = [
                ("Bench Press", "weight_reps", "Chest", ["Triceps", "Shoulders"]),
                ("Squat", "weight_reps", "Quadriceps", ["Glutes", "Hamstrings"]),
                ("Deadlift", "weight_reps", "Back", ["Glutes", "Hamstrings"]),
                ("Pull-ups", "weight_reps", "Back", ["Biceps"]),
                ("Running", "duration", "Cardio", []),
            ]
            
            for i in range(min(page_size, len(exercises))):
                idx = (page - 1) * page_size + i
                if idx < len(exercises):
                    name, ex_type, primary, secondary = exercises[idx]
                    mock_templates.append({
                        "id": f"template_{idx + 1}",
                        "title": name,
                        "type": ex_type,
                        "primary_muscle_group": primary,
                        "secondary_muscle_groups": secondary,
                        "is_custom": False
                    })
            
            return {
                "exercise_templates": mock_templates,
                "page": page,
                "page_count": 1
            }
        
        # Mock exercise template by ID
        if endpoint.startswith("/v1/exercise_templates/"):
            template_id = endpoint.split("/")[-1]
            if template_id.startswith("invalid") or template_id.startswith("nonexistent"):
                raise NotFoundError(f"Exercise template not found: {template_id}")
            
            return {
                "id": template_id,
                "title": "Bench Press",
                "type": "weight_reps",
                "primary_muscle_group": "Chest",
                "secondary_muscle_groups": ["Triceps", "Shoulders"],
                "is_custom": False
            }
        
        # Mock exercise history
        if endpoint.startswith("/v1/exercise_history/"):
            template_id = endpoint.split("/")[-1]
            
            start_date = params.get("start_date")
            end_date = params.get("end_date")
            
            # Validate date formats if provided
            if start_date and start_date.startswith("invalid"):
                raise HevyAPIError("Bad request: Invalid date format")
            if end_date and end_date.startswith("invalid"):
                raise HevyAPIError("Bad request: Invalid date format")
            
            mock_history = []
            for i in range(3):
                workout_time = (datetime.now() - timedelta(days=i * 7)).isoformat() + "Z"
                workout_end = (datetime.now() - timedelta(days=i * 7, hours=-1)).isoformat() + "Z"
                
                mock_history.extend([
                    {
                        "workout_id": f"workout_{i + 1}",
                        "workout_title": f"Push Day {i + 1}",
                        "workout_start_time": workout_time,
                        "workout_end_time": workout_end,
                        "exercise_template_id": template_id,
                        "set_type": "warmup",
                        "weight_kg": 60.0,
                        "reps": 10,
                        "distance_meters": None,
                        "duration_seconds": None,
                        "rpe": None,
                        "custom_metric": None
                    },
                    {
                        "workout_id": f"workout_{i + 1}",
                        "workout_title": f"Push Day {i + 1}",
                        "workout_start_time": workout_time,
                        "workout_end_time": workout_end,
                        "exercise_template_id": template_id,
                        "set_type": "normal",
                        "weight_kg": 80.0,
                        "reps": 8,
                        "distance_meters": None,
                        "duration_seconds": None,
                        "rpe": 8,
                        "custom_metric": None
                    }
                ])
            
            return {"exercise_history": mock_history}
        
        # Mock routines
        if endpoint == "/v1/routines":
            page = params.get("page", 1)
            page_size = params.get("pageSize", 10)
            
            mock_routines = []
            routine_names = ["Push Day", "Pull Day", "Leg Day", "Upper Body", "Full Body"]
            
            for i in range(min(page_size, len(routine_names))):
                created = (datetime.now() - timedelta(days=30 + i)).isoformat() + "Z"
                updated = (datetime.now() - timedelta(days=i)).isoformat() + "Z"
                
                mock_routines.append({
                    "id": f"routine_{i + 1}",
                    "title": routine_names[i],
                    "folder_id": None if i % 2 == 0 else 1,
                    "created_at": created,
                    "updated_at": updated,
                    "exercises": [
                        {
                            "index": 0,
                            "title": "Bench Press",
                            "exercise_template_id": "template_1",
                            "sets": [{"index": 0, "type": "normal"}]
                        }
                    ]
                })
            
            return {
                "routines": mock_routines,
                "page": page,
                "page_count": 1
            }
        
        # Mock routine by ID
        if endpoint.startswith("/v1/routines/"):
            routine_id = endpoint.split("/")[-1]
            if routine_id.startswith("invalid") or routine_id.startswith("nonexistent"):
                raise NotFoundError(f"Routine not found: {routine_id}")
            
            created = (datetime.now() - timedelta(days=30)).isoformat() + "Z"
            updated = datetime.now().isoformat() + "Z"
            
            return {
                "id": routine_id,
                "title": "Push Day Routine",
                "folder_id": None,
                "created_at": created,
                "updated_at": updated,
                "exercises": [
                    {
                        "index": 0,
                        "title": "Bench Press",
                        "exercise_template_id": "template_1",
                        "rest_seconds": 120,
                        "notes": "Focus on form",
                        "supersets_id": None,
                        "sets": [
                            {"index": 0, "type": "warmup", "weight_kg": 60.0, "reps": 10, "rep_range": None},
                            {"index": 1, "type": "normal", "weight_kg": None, "reps": None, "rep_range": {"start": 8, "end": 12}},
                        ]
                    },
                    {
                        "index": 1,
                        "title": "Incline Dumbbell Press",
                        "exercise_template_id": "template_2",
                        "rest_seconds": 90,
                        "notes": None,
                        "supersets_id": None,
                        "sets": [
                            {"index": 0, "type": "normal", "weight_kg": None, "reps": None, "rep_range": {"start": 10, "end": 12}},
                        ]
                    }
                ]
            }
        
        # Default: return empty response
        return {}
    
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        max_retries: int = 3,
    ) -> Dict[str, Any]:
        """Make an HTTP request to the Hevy API with error handling and retry logic.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Optional query parameters
            max_retries: Maximum number of retry attempts for 5xx errors
            
        Returns:
            Parsed JSON response as dictionary
            
        Raises:
            AuthenticationError: If authentication fails (401, 403)
            NotFoundError: If resource is not found (404)
            RateLimitError: If rate limit is exceeded (429)
            HevyAPIError: For other API errors (400, 500)
            NetworkError: For network connectivity issues
        """
        # Return mock data if in test mode
        if self.is_test_mode:
            logger.debug(f"Returning mock data for {endpoint}")
            return self._get_mock_data(endpoint, params)
        
        headers = {
            "api-key": self.config.api_key,
        }
        
        retry_count = 0
        backoff_delay = 1  # Initial delay in seconds
        
        while retry_count <= max_retries:
            try:
                response = await self.client.request(
                    method=method,
                    url=endpoint,
                    headers=headers,
                    params=params,
                )
                
                # Handle successful responses
                if response.status_code == 200:
                    return response.json()
                
                # Handle client errors (4xx)
                if response.status_code == 400:
                    error_msg = f"Bad request: {response.text}"
                    logger.error(error_msg)
                    raise HevyAPIError(error_msg)
                
                if response.status_code == 401:
                    error_msg = "Authentication failed: Invalid API key"
                    logger.error(error_msg)
                    raise AuthenticationError(error_msg)
                
                if response.status_code == 403:
                    error_msg = "Access forbidden: Insufficient permissions"
                    logger.error(error_msg)
                    raise AuthenticationError(error_msg)
                
                if response.status_code == 404:
                    error_msg = f"Resource not found: {endpoint}"
                    logger.error(error_msg)
                    raise NotFoundError(error_msg)
                
                if response.status_code == 429:
                    error_msg = "Rate limit exceeded"
                    logger.warning(error_msg)
                    raise RateLimitError(error_msg)
                
                # Handle server errors (5xx) with retry logic
                if 500 <= response.status_code < 600:
                    if retry_count < max_retries:
                        retry_count += 1
                        logger.warning(
                            f"Server error {response.status_code}, retrying "
                            f"({retry_count}/{max_retries}) after {backoff_delay}s"
                        )
                        await asyncio.sleep(backoff_delay)
                        backoff_delay *= 2  # Exponential backoff
                        continue
                    else:
                        error_msg = f"Server error after {max_retries} retries: {response.status_code}"
                        logger.error(error_msg)
                        raise HevyAPIError(error_msg)
                
                # Handle unexpected status codes
                error_msg = f"Unexpected status code: {response.status_code}"
                logger.error(error_msg)
                raise HevyAPIError(error_msg)
                
            except httpx.RequestError as e:
                error_msg = f"Network error: {str(e)}"
                logger.error(error_msg)
                raise NetworkError(error_msg) from e
            except (AuthenticationError, NotFoundError, RateLimitError, HevyAPIError):
                # Re-raise our custom exceptions
                raise
            except Exception as e:
                error_msg = f"Unexpected error: {str(e)}"
                logger.error(error_msg)
                raise HevyAPIError(error_msg) from e
        
        # Should not reach here, but just in case
        raise HevyAPIError("Max retries exceeded")
    
    async def get_workouts(
        self,
        page: int = 1,
        page_size: int = 10,
    ) -> Dict[str, Any]:
        """Get paginated workout history.
        
        Args:
            page: Page number (default: 1)
            page_size: Number of workouts per page (max: 10)
            
        Returns:
            Dictionary containing workouts, page, and page_count
            
        Raises:
            HevyAPIError: If the API request fails
        """
        # Enforce max page size
        page_size = min(page_size, 10)
        
        params = {
            "page": page,
            "pageSize": page_size,
        }
        
        return await self._make_request("GET", "/v1/workouts", params=params)
    
    async def get_workout_by_id(self, workout_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific workout.
        
        Args:
            workout_id: The workout ID
            
        Returns:
            Dictionary containing workout details
            
        Raises:
            NotFoundError: If the workout is not found
            HevyAPIError: If the API request fails
        """
        return await self._make_request("GET", f"/v1/workouts/{workout_id}")
    
    async def get_workout_count(self) -> Dict[str, Any]:
        """Get the total number of workouts.
        
        Returns:
            Dictionary containing workout_count
            
        Raises:
            HevyAPIError: If the API request fails
        """
        return await self._make_request("GET", "/v1/workouts/count")
    
    async def get_exercise_templates(
        self,
        page: int = 1,
        page_size: int = 100,
    ) -> Dict[str, Any]:
        """Get paginated list of exercise templates.
        
        Args:
            page: Page number (default: 1)
            page_size: Number of templates per page (max: 100)
            
        Returns:
            Dictionary containing exercise_templates, page, and page_count
            
        Raises:
            HevyAPIError: If the API request fails
        """
        # Enforce max page size
        page_size = min(page_size, 100)
        
        params = {
            "page": page,
            "pageSize": page_size,
        }
        
        return await self._make_request("GET", "/v1/exercise_templates", params=params)
    
    async def get_exercise_template_by_id(
        self,
        exercise_template_id: str,
    ) -> Dict[str, Any]:
        """Get detailed information about a specific exercise template.
        
        Args:
            exercise_template_id: The exercise template ID
            
        Returns:
            Dictionary containing exercise template details
            
        Raises:
            NotFoundError: If the exercise template is not found
            HevyAPIError: If the API request fails
        """
        return await self._make_request(
            "GET",
            f"/v1/exercise_templates/{exercise_template_id}"
        )
    
    async def get_exercise_history(
        self,
        exercise_template_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get exercise history for a specific exercise template.
        
        Args:
            exercise_template_id: The exercise template ID
            start_date: Optional start date in ISO 8601 format (e.g., "2025-01-01")
            end_date: Optional end date in ISO 8601 format (e.g., "2025-12-31")
            
        Returns:
            Dictionary containing exercise history entries
            
        Raises:
            HevyAPIError: If the API request fails (including 400 for invalid dates)
            NotFoundError: If the exercise template is not found
        """
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        
        return await self._make_request(
            "GET",
            f"/v1/exercise_history/{exercise_template_id}",
            params=params if params else None,
        )
    
    async def get_routines(
        self,
        page: int = 1,
        page_size: int = 10,
    ) -> Dict[str, Any]:
        """Get paginated list of workout routines.
        
        Args:
            page: Page number (default: 1)
            page_size: Number of routines per page (max: 10)
            
        Returns:
            Dictionary containing routines, page, and page_count
            
        Raises:
            HevyAPIError: If the API request fails
        """
        # Enforce max page size
        page_size = min(page_size, 10)
        
        params = {
            "page": page,
            "pageSize": page_size,
        }
        
        return await self._make_request("GET", "/v1/routines", params=params)
    
    async def get_routine_by_id(self, routine_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific routine.
        
        Args:
            routine_id: The routine ID
            
        Returns:
            Dictionary containing routine details
            
        Raises:
            NotFoundError: If the routine is not found
            HevyAPIError: If the API request fails
        """
        return await self._make_request("GET", f"/v1/routines/{routine_id}")
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
