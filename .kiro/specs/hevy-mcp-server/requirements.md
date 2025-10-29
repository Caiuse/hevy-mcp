# Requirements Document

## Introduction

This feature will create a Model Context Protocol (MCP) server that provides access to workout data from the Hevy fitness tracking app via its API. The MCP server will enable AI assistants to query workout history, exercise details, routines, and other fitness data, allowing users to interact with their Hevy data through natural language conversations.

## Requirements

### Requirement 1: API Authentication

**User Story:** As a user, I want to securely authenticate with the Hevy API, so that the MCP server can access my workout data.

#### Acceptance Criteria

1. WHEN the MCP server starts THEN it SHALL read the Hevy API key from environment variables
2. IF the API key is missing THEN the server SHALL log an error and fail to start
3. WHEN making API requests THEN the server SHALL include the API key in the "api-key" header as a UUID
4. IF authentication fails THEN the server SHALL return a clear error message to the client

### Requirement 2: Workout History Access

**User Story:** As a user, I want to retrieve my workout history, so that I can analyze my training patterns and progress.

#### Acceptance Criteria

1. WHEN a client requests workout history THEN the server SHALL fetch workouts from the Hevy API endpoint /v1/workouts
2. WHEN requesting workouts THEN the server SHALL support pagination parameters (page, pageSize with max 10)
3. WHEN workouts are retrieved THEN the server SHALL return workout details including id, title, description, start_time, end_time, and exercises with sets
4. WHEN requesting a specific workout THEN the server SHALL support lookup by workout ID using /v1/workouts/{workoutId}
5. IF the API request fails THEN the server SHALL return an appropriate error message

### Requirement 3: Exercise Template Access

**User Story:** As a user, I want to query information about exercise templates, so that I can understand exercise details and available exercises.

#### Acceptance Criteria

1. WHEN a client requests exercise templates THEN the server SHALL fetch data from /v1/exercise_templates endpoint
2. WHEN requesting exercise templates THEN the server SHALL support pagination (page, pageSize with max 100)
3. WHEN requesting a specific exercise template THEN the server SHALL support lookup by ID using /v1/exercise_templates/{exerciseTemplateId}
4. WHEN exercise template data is retrieved THEN the server SHALL return details including id, title, type, primary_muscle_group, secondary_muscle_groups, and is_custom flag
5. IF an exercise template is not found THEN the server SHALL return a clear "not found" message

### Requirement 4: Routine Management

**User Story:** As a user, I want to access my workout routines, so that I can review planned workouts and training programs.

#### Acceptance Criteria

1. WHEN a client requests routines THEN the server SHALL fetch routine data from /v1/routines endpoint
2. WHEN requesting routines THEN the server SHALL support pagination (page, pageSize with max 10)
3. WHEN routines are retrieved THEN the server SHALL return routine details including id, title, folder_id, exercises with sets, reps, rest_seconds, and notes
4. WHEN requesting a specific routine THEN the server SHALL support lookup by routine ID using /v1/routines/{routineId}
5. IF no routines exist THEN the server SHALL return an empty list

### Requirement 5: Exercise History Tracking

**User Story:** As a user, I want to retrieve exercise history for specific exercises, so that I can track my progress and performance over time.

#### Acceptance Criteria

1. WHEN a client requests exercise history THEN the server SHALL fetch data from /v1/exercise_history/{exerciseTemplateId} endpoint
2. WHEN exercise history is retrieved THEN the server SHALL return entries including workout_id, workout_title, workout_start_time, weight_kg, reps, distance_meters, duration_seconds, rpe, and set_type
3. WHEN requesting exercise history THEN the server SHALL support optional date range filtering (start_date, end_date in ISO 8601 format)
4. WHEN exercise history is returned THEN it SHALL include all sets performed for that exercise across workouts

### Requirement 6: MCP Tool Definitions

**User Story:** As a developer integrating this MCP server, I want well-defined MCP tools, so that AI assistants can discover and use the available functionality.

#### Acceptance Criteria

1. WHEN the MCP server initializes THEN it SHALL register all available tools with clear names and descriptions
2. WHEN a tool is defined THEN it SHALL include a JSON schema describing required and optional parameters
3. WHEN a tool is called THEN the server SHALL validate input parameters against the schema
4. IF parameters are invalid THEN the server SHALL return a validation error with details
5. WHEN a tool executes successfully THEN it SHALL return structured data in a consistent format

### Requirement 7: Error Handling and Logging

**User Story:** As a user, I want clear error messages and logging, so that I can troubleshoot issues with the MCP server.

#### Acceptance Criteria

1. WHEN an API error occurs THEN the server SHALL log the error details
2. WHEN an error is returned to the client THEN it SHALL include a user-friendly message
3. WHEN the server encounters rate limiting THEN it SHALL return a specific rate limit error
4. WHEN network errors occur THEN the server SHALL return a connectivity error message
5. IF the Hevy API is unavailable THEN the server SHALL indicate service unavailability

### Requirement 8: Configuration Management

**User Story:** As a user, I want to configure the MCP server easily, so that I can customize its behavior for my needs.

#### Acceptance Criteria

1. WHEN the server starts THEN it SHALL read configuration from environment variables
2. WHEN configuration is loaded THEN it SHALL use https://api.hevyapp.com as the base URL
3. WHEN configuration is loaded THEN it SHALL support setting request timeout values
4. IF optional configuration is missing THEN the server SHALL use sensible defaults (page_size: 10, timeout: 30s)
5. WHEN configuration is invalid THEN the server SHALL log specific validation errors
