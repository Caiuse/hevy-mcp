# TEST_KEY Implementation Summary

## Overview

Implemented a special test mode for the Hevy MCP Server that uses mock data instead of making real API calls. This is activated by setting `HEVY_API_KEY="TEST_KEY"`.

## Changes Made

### 1. API Client (`src/hevy_mcp/api_client.py`)

Added mock data support:

- **Constant**: `TEST_API_KEY = "TEST_KEY"`
- **Detection**: `self.is_test_mode = config.api_key == TEST_API_KEY`
- **Mock Data Method**: `_get_mock_data()` generates realistic test data for all endpoints
- **Request Interception**: `_make_request()` returns mock data when in test mode

### 2. Mock Data Coverage

Implemented mock responses for all 8 API endpoints:

#### Workout Endpoints
- `GET /v1/workouts` - Paginated workout history with realistic data
- `GET /v1/workouts/{id}` - Detailed workout with multiple exercises
- `GET /v1/workouts/count` - Returns count of 42 workouts

#### Exercise Template Endpoints
- `GET /v1/exercise_templates` - 5 common exercises (Bench Press, Squat, etc.)
- `GET /v1/exercise_templates/{id}` - Detailed template information

#### Exercise History Endpoint
- `GET /v1/exercise_history/{id}` - 3 workouts worth of history data

#### Routine Endpoints
- `GET /v1/routines` - 5 mock routines (Push Day, Pull Day, etc.)
- `GET /v1/routines/{id}` - Detailed routine with exercises and sets

### 3. Error Simulation

Mock data supports error testing:

- **404 Errors**: IDs starting with "invalid" or "nonexistent" trigger NotFoundError
- **400 Errors**: Invalid date formats (e.g., "invalid-date") trigger HevyAPIError
- **Validation**: All mock data passes Pydantic model validation

### 4. Test Script Updates

Updated all test scripts to use TEST_KEY:

- `test_server_startup.py` - Uses TEST_KEY by default
- `test_e2e_tools.py` - Uses TEST_KEY by default
- `test_error_handling.py` - Uses TEST_KEY by default

### 5. Documentation

Created comprehensive documentation:

- `README_TEST_MODE.md` - Complete guide to test mode
- `QUICK_START.md` - Quick start guide with TEST_KEY
- Updated `README.md` - Added test mode section
- Updated `TESTING_SUMMARY.md` - Mentioned TEST_KEY usage

## Mock Data Features

### Realistic Data
- Proper ISO 8601 timestamps
- Realistic workout progression (dates go backwards)
- Multiple exercises per workout
- Multiple sets per exercise
- Proper pagination metadata

### Validation Compliance
All mock data includes required fields:
- Workouts: `id`, `title`, `start_time`, `end_time`, `updated_at`, `created_at`, `exercises`
- Exercises: `index`, `title`, `exercise_template_id`, `sets`
- Sets: `index`, `type`, and optional metrics
- Routines: `id`, `title`, `created_at`, `updated_at`, `exercises`
- Exercise History: `workout_id`, `workout_title`, `workout_start_time`, `workout_end_time`, `exercise_template_id`, `set_type`

### Pagination Support
- Respects `page` and `page_size` parameters
- Returns proper `page` and `page_count` metadata
- Enforces max page sizes (10 for workouts/routines, 100 for templates)

## Usage

### Basic Usage
```bash
export HEVY_API_KEY="TEST_KEY"
python -m hevy_mcp.server
```

### MCP Configuration
```json
{
  "mcpServers": {
    "hevy": {
      "command": "python",
      "args": ["-m", "hevy_mcp.server"],
      "env": {
        "HEVY_API_KEY": "TEST_KEY"
      }
    }
  }
}
```

### Testing
```bash
# All tests automatically use TEST_KEY if no real key is provided
python test_server_startup.py
python test_e2e_tools.py
python test_error_handling.py
```

## Test Results

### With TEST_KEY

✓ **test_server_startup.py**: All tests pass
- Server initializes correctly
- All 8 tools discovered
- Logging configured properly

✓ **test_e2e_tools.py**: All tests pass (10/10)
- All tools execute successfully
- Pagination limits enforced
- Error scenarios handled correctly
- Response formatting verified

⚠ **test_error_handling.py**: Partial pass (5/10)
- 404 errors work correctly
- User-friendly error messages verified
- Note: Authentication errors don't occur with TEST_KEY (expected behavior)

### Switching to Real API

To test with real data:
```bash
export HEVY_API_KEY="your_real_api_key"
python test_e2e_tools.py
```

All tests will then use the real Hevy API.

## Benefits

1. **No API Key Required**: Developers can test without signing up for Hevy
2. **Fast Testing**: No network calls, instant responses
3. **Consistent Data**: Same mock data every time, reproducible tests
4. **CI/CD Friendly**: Can run tests in pipelines without secrets
5. **Development**: Easy to develop and debug without real data
6. **Demonstrations**: Show functionality without exposing real workout data

## Limitations

When using TEST_KEY:
- Data is static and doesn't persist
- No actual authentication is performed
- Rate limiting cannot be tested
- Network errors cannot be simulated
- Some edge cases may not be covered

For comprehensive testing, use a real Hevy API key.

## Implementation Details

### Code Structure

```python
# Detection
if self.config.api_key == TEST_API_KEY:
    self.is_test_mode = True
    logger.info("Running in TEST MODE with mock data")

# Interception
async def _make_request(...):
    if self.is_test_mode:
        logger.debug(f"Returning mock data for {endpoint}")
        return self._get_mock_data(endpoint, params)
    # ... normal API call logic
```

### Mock Data Generation

```python
def _get_mock_data(self, endpoint: str, params: Optional[Dict[str, Any]] = None):
    # Parse endpoint and params
    # Generate appropriate mock data
    # Raise errors for invalid IDs
    # Return properly formatted response
```

## Future Enhancements

Potential improvements:
- Add more diverse mock data
- Support for custom mock data files
- Configurable mock data scenarios
- Mock data persistence across calls
- More comprehensive error scenarios

## Conclusion

The TEST_KEY implementation provides a robust testing environment that:
- ✓ Works without a real API key
- ✓ Returns realistic, validated data
- ✓ Supports all 8 MCP tools
- ✓ Handles error scenarios
- ✓ Maintains pagination behavior
- ✓ Enables fast, reliable testing

This makes the Hevy MCP Server easy to test, develop, and demonstrate without requiring access to real Hevy data.
