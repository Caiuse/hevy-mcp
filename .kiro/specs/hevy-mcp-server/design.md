# Design Document: Hevy MCP Server

## Overview

The Hevy MCP server will be implemented as a Python-based MCP server using the FastMCP framework. It will act as a bridge between AI assistants and the Hevy API, exposing workout data through well-defined MCP tools. The server will handle authentication, API communication, error handling, and data transformation to provide a seamless experience for querying fitness data.

## Architecture

### High-Level Architecture

```mermaid
graph LR
    A[AI Assistant/MCP Client] -->|MCP Protocol| B[Hevy MCP Server]
    B -->|HTTPS| C[Hevy API]
    B -->|Read| D[Environment Config]
    
    subgraph "Hevy MCP Server"
        B1[MCP Tools Layer]
        B2[API Client Layer]
        B3[Data Transformation Layer]
        B4[Error Handler]
        
        B1 --> B2
        B2 --> B3
        B2 --> B4
    end
```

### Technology Stack

- **Language**: Python 3.10+
- **MCP Framework**: FastMCP (or mcp Python SDK)
- **HTTP Client**: httpx (async support)
- **Configuration**: python-dotenv for environment variables
- **Validation**: Pydantic for data models and validation

### Project Structure

```
hevy-mcp-server/
├── src/
│   ├── hevy_mcp/
│   │   ├── __init__.py
│   │   ├── server.py          # Main MCP server setup
│   │   ├── tools.py            # MCP tool definitions
│   │   ├── api_client.py       # Hevy API client
│   │   ├── models.py           # Pydantic data models
│   │   ├── config.py           # Configuration management
│   │   └── errors.py           # Custom exceptions
├── tests/
│   ├── test_tools.py
│   ├── test_api_client.py
│   └── test_models.py
├── pyproject.toml
├── README.md
└── .env.example
```

## Components and Interfaces

### 1. Configuration Module (`config.py`)

**Purpose**: Manage server configuration from environment variables.

**Interface**:
```python
class HevyConfig:
    api_key: str                    # Required: Hevy API key (UUID format)
    api_base_url: str = "https://api.hevyapp.com"
    request_timeout: int = 30       # Seconds
    default_page_size: int = 10     # Default page size for paginated requests
    log_level: str = "INFO"
    
    @classmethod
    def from_env() -> HevyConfig
```

**Behavior**:
- Load configuration on server startup
- Validate required fields (api_key)
- Provide defaults for optional fields
- Raise ConfigurationError if validation fails

### 2. API Client Module (`api_client.py`)

**Purpose**: Handle all communication with the Hevy API.

**Interface**:
```python
class HevyAPIClient:
    def __init__(self, config: HevyConfig)
    
    async def get_workouts(
        self,
        page: int = 1,
        page_size: int = 10
    ) -> dict
    
    async def get_workout_by_id(self, workout_id: str) -> dict
    
    async def get_workout_count(self) -> dict
    
    async def get_exercise_templates(
        self,
        page: int = 1,
        page_size: int = 100
    ) -> dict
    
    async def get_exercise_template_by_id(self, exercise_template_id: str) -> dict
    
    async def get_exercise_history(
        self,
        exercise_template_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> dict
    
    async def get_routines(
        self,
        page: int = 1,
        page_size: int = 10
    ) -> dict
    
    async def get_routine_by_id(self, routine_id: str) -> dict
```

**Behavior**:
- Use httpx.AsyncClient for async HTTP requests
- Include API key in "api-key" header (UUID format)
- Handle rate limiting with exponential backoff
- Parse JSON responses
- Raise specific exceptions for different error types (400, 403, 404, 500)

### 3. Data Models Module (`models.py`)

**Purpose**: Define Pydantic models for data validation and transformation.

**Models**:
```python
class ExerciseTemplate(BaseModel):
    id: str
    title: str
    type: str  # weight_reps, reps_only, bodyweight_reps, etc.
    primary_muscle_group: Optional[str]
    secondary_muscle_groups: List[str]
    is_custom: bool

class WorkoutSet(BaseModel):
    index: int
    type: str  # normal, warmup, dropset, failure
    weight_kg: Optional[float]
    reps: Optional[int]
    distance_meters: Optional[int]
    duration_seconds: Optional[int]
    rpe: Optional[float]
    custom_metric: Optional[float]

class WorkoutExercise(BaseModel):
    index: int
    title: str
    notes: Optional[str]
    exercise_template_id: str
    supersets_id: Optional[int]
    sets: List[WorkoutSet]

class Workout(BaseModel):
    id: str
    title: str
    description: Optional[str]
    routine_id: Optional[str]
    start_time: str  # ISO 8601
    end_time: str  # ISO 8601
    updated_at: str
    created_at: str
    exercises: List[WorkoutExercise]

class RoutineSet(BaseModel):
    index: int
    type: str
    weight_kg: Optional[float]
    reps: Optional[int]
    rep_range: Optional[dict]  # {start: int, end: int}
    distance_meters: Optional[int]
    duration_seconds: Optional[int]
    rpe: Optional[float]
    custom_metric: Optional[float]

class RoutineExercise(BaseModel):
    index: int
    title: str
    rest_seconds: Optional[int]
    notes: Optional[str]
    exercise_template_id: str
    supersets_id: Optional[int]
    sets: List[RoutineSet]

class Routine(BaseModel):
    id: str
    title: str
    folder_id: Optional[int]
    updated_at: str
    created_at: str
    exercises: List[RoutineExercise]

class ExerciseHistoryEntry(BaseModel):
    workout_id: str
    workout_title: str
    workout_start_time: str
    workout_end_time: str
    exercise_template_id: str
    weight_kg: Optional[float]
    reps: Optional[int]
    distance_meters: Optional[int]
    duration_seconds: Optional[int]
    rpe: Optional[float]
    custom_metric: Optional[float]
    set_type: str
```

### 4. MCP Tools Module (`tools.py`)

**Purpose**: Define MCP tools that expose Hevy data to AI assistants.

**Tools**:

1. **get_workout_history**
   - Description: "Retrieve paginated workout history"
   - Parameters: page (optional, default 1), page_size (optional, default 10, max 10)
   - Returns: Paginated list of workouts with exercises and sets

2. **get_workout_details**
   - Description: "Get detailed information about a specific workout"
   - Parameters: workout_id (required)
   - Returns: Complete workout data including all exercises and sets

3. **get_workout_count**
   - Description: "Get the total number of workouts on the account"
   - Parameters: None
   - Returns: Total workout count

4. **get_exercise_templates**
   - Description: "Retrieve paginated list of exercise templates"
   - Parameters: page (optional, default 1), page_size (optional, default 100, max 100)
   - Returns: List of exercise templates with details

5. **get_exercise_template_details**
   - Description: "Get detailed information about a specific exercise template"
   - Parameters: exercise_template_id (required)
   - Returns: Exercise template details including muscle groups and type

6. **get_exercise_history**
   - Description: "Get exercise history for a specific exercise template"
   - Parameters: exercise_template_id (required), start_date (optional, ISO 8601), end_date (optional, ISO 8601)
   - Returns: List of exercise history entries across workouts

7. **get_routines**
   - Description: "Retrieve paginated list of workout routines"
   - Parameters: page (optional, default 1), page_size (optional, default 10, max 10)
   - Returns: List of routines with exercise plans

8. **get_routine_details**
   - Description: "Get detailed information about a specific routine"
   - Parameters: routine_id (required)
   - Returns: Complete routine data with exercises, sets, reps, and rest periods

**Implementation Pattern**:
```python
@mcp.tool()
async def get_workout_history(
    page: int = 1,
    page_size: int = 10
) -> str:
    """Retrieve paginated workout history."""
    try:
        client = get_api_client()
        data = await client.get_workouts(page, page_size)
        workouts = [Workout(**w) for w in data.get('workouts', [])]
        page_info = f"Page {data.get('page')} of {data.get('page_count')}"
        return format_response(workouts, page_info)
    except HevyAPIError as e:
        return format_error(e)
```

### 5. Error Handling Module (`errors.py`)

**Purpose**: Define custom exceptions for different error scenarios.

**Exceptions**:
```python
class HevyMCPError(Exception):
    """Base exception for Hevy MCP server"""

class ConfigurationError(HevyMCPError):
    """Configuration validation failed"""

class HevyAPIError(HevyMCPError):
    """Base exception for Hevy API errors"""

class AuthenticationError(HevyAPIError):
    """API authentication failed"""

class RateLimitError(HevyAPIError):
    """API rate limit exceeded"""

class NotFoundError(HevyAPIError):
    """Requested resource not found"""

class NetworkError(HevyAPIError):
    """Network connectivity issue"""
```

### 6. Server Module (`server.py`)

**Purpose**: Initialize and run the MCP server.

**Responsibilities**:
- Load configuration
- Initialize API client
- Register MCP tools
- Set up logging
- Handle server lifecycle

**Implementation**:
```python
from fastmcp import FastMCP

mcp = FastMCP("hevy-workout-data")

# Configuration loaded at module level
config = HevyConfig.from_env()
api_client = HevyAPIClient(config)

# Tools registered via decorators in tools.py

if __name__ == "__main__":
    mcp.run()
```

## Data Models

### API Response Transformation

The Hevy API returns data in specific formats that need to be transformed for MCP clients:

**Workout Response** (from Hevy API):
```json
{
  "workouts": [
    {
      "id": "workout_123",
      "title": "Push Day",
      "start_time": "2025-10-29T10:00:00Z",
      "exercises": [
        {
          "exercise_template_id": "ex_456",
          "sets": [
            {"weight_kg": 100, "reps": 8}
          ]
        }
      ]
    }
  ]
}
```

**Transformed for MCP** (user-friendly format):
```json
{
  "workouts": [
    {
      "id": "workout_123",
      "title": "Push Day",
      "date": "October 29, 2025",
      "duration": "45 minutes",
      "exercises": [
        {
          "name": "Bench Press",
          "sets": [
            {"set": 1, "weight": "100 kg", "reps": 8}
          ]
        }
      ]
    }
  ]
}
```

## Error Handling

### Error Handling Strategy

1. **API Errors**: Catch HTTP errors and transform into user-friendly messages
2. **Validation Errors**: Use Pydantic validation to catch malformed data
3. **Network Errors**: Implement retry logic with exponential backoff
4. **Rate Limiting**: Detect 429 responses and provide clear feedback

### Error Response Format

All MCP tools will return errors in a consistent format:

```python
{
    "success": False,
    "error": {
        "type": "AuthenticationError",
        "message": "Invalid API key. Please check your HEVY_API_KEY environment variable.",
        "details": "HTTP 401: Unauthorized"
    }
}
```

### Logging Strategy

- Use Python's logging module
- Log levels:
  - DEBUG: API request/response details
  - INFO: Tool invocations, successful operations
  - WARNING: Retries, rate limiting
  - ERROR: API errors, validation failures
  - CRITICAL: Configuration errors, server startup failures

## Testing Strategy

### Unit Tests

1. **Configuration Tests** (`test_config.py`)
   - Test loading from environment variables
   - Test validation of required fields
   - Test default values

2. **API Client Tests** (`test_api_client.py`)
   - Mock HTTP responses using pytest-httpx
   - Test successful API calls
   - Test error handling for different HTTP status codes
   - Test retry logic for transient failures

3. **Model Tests** (`test_models.py`)
   - Test Pydantic model validation
   - Test data transformation
   - Test edge cases (missing optional fields)

4. **Tool Tests** (`test_tools.py`)
   - Test each MCP tool with valid inputs
   - Test parameter validation
   - Test error responses

### Integration Tests

1. **End-to-End Tests**
   - Test MCP server startup
   - Test tool discovery
   - Test tool execution with real API (using test account)

### Testing Tools

- pytest: Test framework
- pytest-asyncio: Async test support
- pytest-httpx: HTTP mocking
- pytest-env: Environment variable management for tests

## Deployment and Configuration

### Environment Variables

Required:
- `HEVY_API_KEY`: Hevy API authentication key

Optional:
- `HEVY_API_BASE_URL`: Override default API URL (default: https://api.hevyapp.com)
- `HEVY_REQUEST_TIMEOUT`: Request timeout in seconds (default: 30)
- `LOG_LEVEL`: Logging level (default: INFO)

### MCP Configuration

Users will add the server to their MCP configuration:

```json
{
  "mcpServers": {
    "hevy": {
      "command": "uvx",
      "args": ["hevy-mcp-server"],
      "env": {
        "HEVY_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

### Installation

The server will be packaged as a Python package installable via pip/uvx:

```bash
uvx hevy-mcp-server
```

Or for development:

```bash
pip install -e .
```

## Security Considerations

1. **API Key Storage**: Never log or expose API keys
2. **Input Validation**: Validate all user inputs using Pydantic
3. **Rate Limiting**: Respect Hevy API rate limits
4. **Error Messages**: Don't expose sensitive information in error messages
5. **HTTPS Only**: All API communication over HTTPS

## Performance Considerations

1. **Async Operations**: Use async/await for all I/O operations
2. **Connection Pooling**: Reuse HTTP connections via httpx.AsyncClient
3. **Pagination**: Support pagination for large datasets
4. **Caching**: Consider caching exercise definitions (rarely change)
5. **Timeouts**: Set reasonable timeouts to prevent hanging requests
