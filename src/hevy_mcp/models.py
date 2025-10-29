"""Pydantic data models for Hevy API responses."""

from typing import List, Optional
from pydantic import BaseModel


class ExerciseTemplate(BaseModel):
    """Model for exercise template data."""
    id: str
    title: str
    type: str  # weight_reps, reps_only, bodyweight_reps, etc.
    primary_muscle_group: Optional[str] = None
    secondary_muscle_groups: List[str] = []
    is_custom: bool


class WorkoutSet(BaseModel):
    """Model for a single set within a workout exercise."""
    index: int
    type: str  # normal, warmup, dropset, failure
    weight_kg: Optional[float] = None
    reps: Optional[int] = None
    distance_meters: Optional[int] = None
    duration_seconds: Optional[int] = None
    rpe: Optional[float] = None
    custom_metric: Optional[float] = None


class WorkoutExercise(BaseModel):
    """Model for an exercise within a workout."""
    index: int
    title: str
    notes: Optional[str] = None
    exercise_template_id: str
    supersets_id: Optional[int] = None
    sets: List[WorkoutSet]


class Workout(BaseModel):
    """Model for a complete workout."""
    id: str
    title: str
    description: Optional[str] = None
    routine_id: Optional[str] = None
    start_time: str  # ISO 8601
    end_time: str  # ISO 8601
    updated_at: str
    created_at: str
    exercises: List[WorkoutExercise]


class RoutineSet(BaseModel):
    """Model for a set within a routine exercise."""
    index: int
    type: str
    weight_kg: Optional[float] = None
    reps: Optional[int] = None
    rep_range: Optional[dict] = None  # {start: int, end: int}
    distance_meters: Optional[int] = None
    duration_seconds: Optional[int] = None
    rpe: Optional[float] = None
    custom_metric: Optional[float] = None


class RoutineExercise(BaseModel):
    """Model for an exercise within a routine."""
    index: int
    title: str
    rest_seconds: Optional[int] = None
    notes: Optional[str] = None
    exercise_template_id: str
    supersets_id: Optional[int] = None
    sets: List[RoutineSet]


class Routine(BaseModel):
    """Model for a workout routine."""
    id: str
    title: str
    folder_id: Optional[int] = None
    updated_at: str
    created_at: str
    exercises: List[RoutineExercise]


class ExerciseHistoryEntry(BaseModel):
    """Model for an exercise history entry."""
    workout_id: str
    workout_title: str
    workout_start_time: str
    workout_end_time: str
    exercise_template_id: str
    weight_kg: Optional[float] = None
    reps: Optional[int] = None
    distance_meters: Optional[int] = None
    duration_seconds: Optional[int] = None
    rpe: Optional[float] = None
    custom_metric: Optional[float] = None
    set_type: str
