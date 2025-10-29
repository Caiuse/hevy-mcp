"""MCP tool definitions for Hevy API access."""

import logging
from typing import Optional
from datetime import datetime

from .server import mcp, api_client
from .models import Workout
from .errors import HevyAPIError, NotFoundError

logger = logging.getLogger(__name__)


def format_datetime(iso_string: str) -> str:
    """Format ISO 8601 datetime string to human-readable format."""
    try:
        dt = datetime.fromisoformat(iso_string.replace('Z', '+00:00'))
        return dt.strftime("%B %d, %Y at %I:%M %p")
    except Exception:
        return iso_string


def format_duration(start: str, end: str) -> str:
    """Calculate and format duration between two ISO 8601 timestamps."""
    try:
        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
        duration = end_dt - start_dt
        minutes = int(duration.total_seconds() / 60)
        return f"{minutes} minutes"
    except Exception:
        return "Unknown duration"


@mcp.tool()
async def get_workout_history(page: int = 1, page_size: int = 10) -> str:
    """Retrieve paginated workout history from Hevy.
    
    Args:
        page: Page number (default: 1)
        page_size: Number of workouts per page (default: 10, max: 10)
    
    Returns:
        Formatted string with workout summaries and pagination info
    """
    try:
        # Enforce max page size
        page_size = min(page_size, 10)
        
        # Call API
        data = await api_client.get_workouts(page=page, page_size=page_size)
        
        # Parse workouts
        workouts_data = data.get('workouts', [])
        workouts = [Workout(**w) for w in workouts_data]
        
        # Format response
        if not workouts:
            return "No workouts found."
        
        result = []
        result.append(f"Workout History (Page {data.get('page', page)} of {data.get('page_count', 1)})")
        result.append("=" * 60)
        result.append("")
        
        for workout in workouts:
            result.append(f"📋 {workout.title}")
            result.append(f"   ID: {workout.id}")
            result.append(f"   Date: {format_datetime(workout.start_time)}")
            result.append(f"   Duration: {format_duration(workout.start_time, workout.end_time)}")
            result.append(f"   Exercises: {len(workout.exercises)}")
            
            if workout.description:
                result.append(f"   Description: {workout.description}")
            
            result.append("")
        
        result.append(f"Showing {len(workouts)} workout(s) on this page")
        
        return "\n".join(result)
        
    except HevyAPIError as e:
        error_msg = f"Error retrieving workout history: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg



@mcp.tool()
async def get_workout_details(workout_id: str) -> str:
    """Get detailed information about a specific workout.
    
    Args:
        workout_id: The workout ID (required)
    
    Returns:
        Formatted string with detailed workout information including all exercises, sets, reps, weight, and notes
    """
    try:
        # Call API
        data = await api_client.get_workout_by_id(workout_id)
        
        # Parse workout
        workout = Workout(**data)
        
        # Format response
        result = []
        result.append(f"📋 Workout: {workout.title}")
        result.append("=" * 60)
        result.append(f"ID: {workout.id}")
        result.append(f"Date: {format_datetime(workout.start_time)}")
        result.append(f"Duration: {format_duration(workout.start_time, workout.end_time)}")
        
        if workout.description:
            result.append(f"Description: {workout.description}")
        
        if workout.routine_id:
            result.append(f"Routine ID: {workout.routine_id}")
        
        result.append("")
        result.append(f"Exercises ({len(workout.exercises)}):")
        result.append("-" * 60)
        
        for exercise in workout.exercises:
            result.append("")
            result.append(f"💪 {exercise.title}")
            result.append(f"   Exercise Template ID: {exercise.exercise_template_id}")
            
            if exercise.notes:
                result.append(f"   Notes: {exercise.notes}")
            
            if exercise.supersets_id is not None:
                result.append(f"   Superset ID: {exercise.supersets_id}")
            
            result.append(f"   Sets ({len(exercise.sets)}):")
            
            for set_data in exercise.sets:
                set_info = [f"      Set {set_data.index}"]
                
                if set_data.type != "normal":
                    set_info.append(f"({set_data.type})")
                
                set_info.append(":")
                
                details = []
                if set_data.weight_kg is not None:
                    details.append(f"{set_data.weight_kg} kg")
                if set_data.reps is not None:
                    details.append(f"{set_data.reps} reps")
                if set_data.distance_meters is not None:
                    details.append(f"{set_data.distance_meters} m")
                if set_data.duration_seconds is not None:
                    details.append(f"{set_data.duration_seconds} sec")
                if set_data.rpe is not None:
                    details.append(f"RPE {set_data.rpe}")
                if set_data.custom_metric is not None:
                    details.append(f"Custom: {set_data.custom_metric}")
                
                set_info.append(" ".join(details) if details else "No data")
                result.append(" ".join(set_info))
        
        return "\n".join(result)
        
    except NotFoundError:
        error_msg = f"Workout not found: {workout_id}"
        logger.error(error_msg)
        return error_msg
    except HevyAPIError as e:
        error_msg = f"Error retrieving workout details: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg



@mcp.tool()
async def get_workout_count() -> str:
    """Get the total number of workouts on the account.
    
    Returns:
        Formatted string with total workout count
    """
    try:
        # Call API
        data = await api_client.get_workout_count()
        
        # Extract count
        count = data.get('workout_count', 0)
        
        # Format response
        return f"Total workouts: {count}"
        
    except HevyAPIError as e:
        error_msg = f"Error retrieving workout count: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg



@mcp.tool()
async def get_exercise_templates(page: int = 1, page_size: int = 100) -> str:
    """Retrieve paginated list of exercise templates.
    
    Args:
        page: Page number (default: 1)
        page_size: Number of templates per page (default: 100, max: 100)
    
    Returns:
        Formatted string with exercise template list including title, type, muscle groups, and pagination info
    """
    try:
        # Enforce max page size
        page_size = min(page_size, 100)
        
        # Call API
        data = await api_client.get_exercise_templates(page=page, page_size=page_size)
        
        # Parse exercise templates
        from .models import ExerciseTemplate
        templates_data = data.get('exercise_templates', [])
        templates = [ExerciseTemplate(**t) for t in templates_data]
        
        # Format response
        if not templates:
            return "No exercise templates found."
        
        result = []
        result.append(f"Exercise Templates (Page {data.get('page', page)} of {data.get('page_count', 1)})")
        result.append("=" * 60)
        result.append("")
        
        for template in templates:
            result.append(f"🏋️  {template.title}")
            result.append(f"   ID: {template.id}")
            result.append(f"   Type: {template.type}")
            
            if template.primary_muscle_group:
                result.append(f"   Primary Muscle: {template.primary_muscle_group}")
            
            if template.secondary_muscle_groups:
                result.append(f"   Secondary Muscles: {', '.join(template.secondary_muscle_groups)}")
            
            result.append(f"   Custom: {'Yes' if template.is_custom else 'No'}")
            result.append("")
        
        result.append(f"Showing {len(templates)} exercise template(s) on this page")
        
        return "\n".join(result)
        
    except HevyAPIError as e:
        error_msg = f"Error retrieving exercise templates: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg



@mcp.tool()
async def get_exercise_template_details(exercise_template_id: str) -> str:
    """Get detailed information about a specific exercise template.
    
    Args:
        exercise_template_id: The exercise template ID (required)
    
    Returns:
        Formatted string with detailed exercise template information including all fields
    """
    try:
        # Call API
        data = await api_client.get_exercise_template_by_id(exercise_template_id)
        
        # Parse exercise template
        from .models import ExerciseTemplate
        template = ExerciseTemplate(**data)
        
        # Format response
        result = []
        result.append(f"🏋️  Exercise Template: {template.title}")
        result.append("=" * 60)
        result.append(f"ID: {template.id}")
        result.append(f"Type: {template.type}")
        
        if template.primary_muscle_group:
            result.append(f"Primary Muscle Group: {template.primary_muscle_group}")
        else:
            result.append("Primary Muscle Group: Not specified")
        
        if template.secondary_muscle_groups:
            result.append(f"Secondary Muscle Groups: {', '.join(template.secondary_muscle_groups)}")
        else:
            result.append("Secondary Muscle Groups: None")
        
        result.append(f"Custom Exercise: {'Yes' if template.is_custom else 'No'}")
        
        return "\n".join(result)
        
    except NotFoundError:
        error_msg = f"Exercise template not found: {exercise_template_id}"
        logger.error(error_msg)
        return error_msg
    except HevyAPIError as e:
        error_msg = f"Error retrieving exercise template details: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg



@mcp.tool()
async def get_exercise_history(
    exercise_template_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> str:
    """Get exercise history for a specific exercise template.
    
    Args:
        exercise_template_id: The exercise template ID (required)
        start_date: Optional start date in ISO 8601 format (e.g., "2025-01-01")
        end_date: Optional end date in ISO 8601 format (e.g., "2025-12-31")
    
    Returns:
        Formatted string with exercise history including workout context, weights, reps, and dates
    """
    try:
        # Call API
        data = await api_client.get_exercise_history(
            exercise_template_id=exercise_template_id,
            start_date=start_date,
            end_date=end_date
        )
        
        # Parse exercise history entries
        from .models import ExerciseHistoryEntry
        entries_data = data.get('exercise_history', [])
        entries = [ExerciseHistoryEntry(**e) for e in entries_data]
        
        # Format response
        if not entries:
            date_range = ""
            if start_date and end_date:
                date_range = f" between {start_date} and {end_date}"
            elif start_date:
                date_range = f" from {start_date}"
            elif end_date:
                date_range = f" until {end_date}"
            return f"No exercise history found for template {exercise_template_id}{date_range}."
        
        result = []
        result.append(f"Exercise History for Template: {exercise_template_id}")
        
        if start_date or end_date:
            date_range = []
            if start_date:
                date_range.append(f"From: {start_date}")
            if end_date:
                date_range.append(f"To: {end_date}")
            result.append(f"Date Range: {' | '.join(date_range)}")
        
        result.append("=" * 60)
        result.append("")
        
        # Group by workout
        current_workout_id = None
        for entry in entries:
            if entry.workout_id != current_workout_id:
                current_workout_id = entry.workout_id
                result.append(f"📋 {entry.workout_title}")
                result.append(f"   Workout ID: {entry.workout_id}")
                result.append(f"   Date: {format_datetime(entry.workout_start_time)}")
                result.append(f"   Duration: {format_duration(entry.workout_start_time, entry.workout_end_time)}")
                result.append("")
            
            # Format set details
            set_info = [f"   • Set ({entry.set_type})"]
            
            details = []
            if entry.weight_kg is not None:
                details.append(f"{entry.weight_kg} kg")
            if entry.reps is not None:
                details.append(f"{entry.reps} reps")
            if entry.distance_meters is not None:
                details.append(f"{entry.distance_meters} m")
            if entry.duration_seconds is not None:
                details.append(f"{entry.duration_seconds} sec")
            if entry.rpe is not None:
                details.append(f"RPE {entry.rpe}")
            if entry.custom_metric is not None:
                details.append(f"Custom: {entry.custom_metric}")
            
            set_info.append(": " + " | ".join(details) if details else ": No data")
            result.append("".join(set_info))
        
        result.append("")
        result.append(f"Total sets: {len(entries)}")
        
        return "\n".join(result)
        
    except HevyAPIError as e:
        # Handle 400 errors for invalid date formats
        if "Bad request" in str(e):
            error_msg = f"Invalid date format. Please use ISO 8601 format (e.g., '2025-01-01'): {str(e)}"
        else:
            error_msg = f"Error retrieving exercise history: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg



@mcp.tool()
async def get_routines(page: int = 1, page_size: int = 10) -> str:
    """Retrieve paginated list of workout routines.
    
    Args:
        page: Page number (default: 1)
        page_size: Number of routines per page (default: 10, max: 10)
    
    Returns:
        Formatted string with routine list including names, exercise counts, and pagination info
    """
    try:
        # Enforce max page size
        page_size = min(page_size, 10)
        
        # Call API
        data = await api_client.get_routines(page=page, page_size=page_size)
        
        # Parse routines
        from .models import Routine
        routines_data = data.get('routines', [])
        routines = [Routine(**r) for r in routines_data]
        
        # Format response
        if not routines:
            return "No routines found."
        
        result = []
        result.append(f"Workout Routines (Page {data.get('page', page)} of {data.get('page_count', 1)})")
        result.append("=" * 60)
        result.append("")
        
        for routine in routines:
            result.append(f"📝 {routine.title}")
            result.append(f"   ID: {routine.id}")
            result.append(f"   Exercises: {len(routine.exercises)}")
            
            if routine.folder_id is not None:
                result.append(f"   Folder ID: {routine.folder_id}")
            
            result.append(f"   Created: {format_datetime(routine.created_at)}")
            result.append(f"   Updated: {format_datetime(routine.updated_at)}")
            result.append("")
        
        result.append(f"Showing {len(routines)} routine(s) on this page")
        
        return "\n".join(result)
        
    except HevyAPIError as e:
        error_msg = f"Error retrieving routines: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg



@mcp.tool()
async def get_routine_details(routine_id: str) -> str:
    """Get detailed information about a specific routine.
    
    Args:
        routine_id: The routine ID (required)
    
    Returns:
        Formatted string with detailed routine information including exercises, sets, reps, rep_range, rest_seconds, and notes
    """
    try:
        # Call API
        data = await api_client.get_routine_by_id(routine_id)
        
        # Parse routine
        from .models import Routine
        routine = Routine(**data)
        
        # Format response
        result = []
        result.append(f"📝 Routine: {routine.title}")
        result.append("=" * 60)
        result.append(f"ID: {routine.id}")
        
        if routine.folder_id is not None:
            result.append(f"Folder ID: {routine.folder_id}")
        
        result.append(f"Created: {format_datetime(routine.created_at)}")
        result.append(f"Updated: {format_datetime(routine.updated_at)}")
        result.append("")
        result.append(f"Exercises ({len(routine.exercises)}):")
        result.append("-" * 60)
        
        for exercise in routine.exercises:
            result.append("")
            result.append(f"💪 {exercise.title}")
            result.append(f"   Exercise Template ID: {exercise.exercise_template_id}")
            
            if exercise.rest_seconds is not None:
                result.append(f"   Rest: {exercise.rest_seconds} seconds")
            
            if exercise.notes:
                result.append(f"   Notes: {exercise.notes}")
            
            if exercise.supersets_id is not None:
                result.append(f"   Superset ID: {exercise.supersets_id}")
            
            result.append(f"   Sets ({len(exercise.sets)}):")
            
            for set_data in exercise.sets:
                set_info = [f"      Set {set_data.index}"]
                
                if set_data.type != "normal":
                    set_info.append(f"({set_data.type})")
                
                set_info.append(":")
                
                details = []
                if set_data.weight_kg is not None:
                    details.append(f"{set_data.weight_kg} kg")
                if set_data.reps is not None:
                    details.append(f"{set_data.reps} reps")
                if set_data.rep_range is not None:
                    start = set_data.rep_range.get('start', '?')
                    end = set_data.rep_range.get('end', '?')
                    details.append(f"{start}-{end} reps")
                if set_data.distance_meters is not None:
                    details.append(f"{set_data.distance_meters} m")
                if set_data.duration_seconds is not None:
                    details.append(f"{set_data.duration_seconds} sec")
                if set_data.rpe is not None:
                    details.append(f"RPE {set_data.rpe}")
                if set_data.custom_metric is not None:
                    details.append(f"Custom: {set_data.custom_metric}")
                
                set_info.append(" ".join(details) if details else "No data")
                result.append(" ".join(set_info))
        
        return "\n".join(result)
        
    except NotFoundError:
        error_msg = f"Routine not found: {routine_id}"
        logger.error(error_msg)
        return error_msg
    except HevyAPIError as e:
        error_msg = f"Error retrieving routine details: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return error_msg
