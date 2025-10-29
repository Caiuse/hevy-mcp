# Test Mode with Mock Data

The Hevy MCP Server supports a special test mode that returns mock data instead of making real API calls. This is useful for:
- Testing the server without a real Hevy API key
- Development and debugging
- CI/CD pipelines
- Demonstrations

## Enabling Test Mode

Set the API key to `TEST_KEY`:

```bash
export HEVY_API_KEY="TEST_KEY"
```

Or in your MCP configuration:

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

## Mock Data Behavior

When `HEVY_API_KEY` is set to `TEST_KEY`, the server will:

### ✓ Return Mock Data For:
- **Workout History**: Returns 10 mock workouts per page with realistic data
- **Workout Details**: Returns detailed workout with multiple exercises and sets
- **Workout Count**: Returns a count of 42 workouts
- **Exercise Templates**: Returns 5 common exercises (Bench Press, Squat, Deadlift, Pull-ups, Running)
- **Exercise Template Details**: Returns detailed template information
- **Exercise History**: Returns 3 workouts worth of history with multiple sets
- **Routines**: Returns 5 mock routines (Push Day, Pull Day, Leg Day, Upper Body, Full Body)
- **Routine Details**: Returns detailed routine with exercises and sets

### ✓ Simulate Errors For:
- **404 Errors**: IDs starting with "invalid" or "nonexistent" will return 404 errors
- **400 Errors**: Invalid date formats (e.g., "invalid-date") will return 400 errors

### ✓ Pagination Support:
- Respects page and page_size parameters
- Returns proper pagination metadata (page, page_count)
- Enforces max page sizes (10 for workouts/routines, 100 for templates)

## Example Mock Data

### Workout History
```json
{
  "workouts": [
    {
      "id": "workout_1",
      "title": "Mock Workout 1",
      "description": "Test workout description 1",
      "start_time": "2025-10-28T10:00:00Z",
      "end_time": "2025-10-28T11:00:00Z",
      "updated_at": "2025-10-28T11:00:00Z",
      "created_at": "2025-10-27T10:00:00Z",
      "exercises": [...]
    }
  ],
  "page": 1,
  "page_count": 5
}
```

### Exercise Templates
```json
{
  "exercise_templates": [
    {
      "id": "template_1",
      "title": "Bench Press",
      "type": "weight_reps",
      "primary_muscle_group": "Chest",
      "secondary_muscle_groups": ["Triceps", "Shoulders"],
      "is_custom": false
    }
  ],
  "page": 1,
  "page_count": 1
}
```

## Testing Error Scenarios

To test error handling with TEST_KEY:

```python
# Test 404 error
result = await get_workout_details(workout_id="invalid_id_12345")
# Returns: "Workout not found: invalid_id_12345"

# Test 400 error
result = await get_exercise_history(
    exercise_template_id="template_1",
    start_date="invalid-date"
)
# Returns: "Bad request: Invalid date format"
```

## Running Tests with TEST_KEY

All test scripts automatically use TEST_KEY if no real API key is provided:

```bash
# Run tests with mock data
python test_server_startup.py
python test_e2e_tools.py

# Run tests with real API
export HEVY_API_KEY="your_real_api_key"
python test_e2e_tools.py
```

## Limitations

When using TEST_KEY:
- Data is static and doesn't persist between calls
- No actual authentication is performed
- Rate limiting is not tested
- Network errors cannot be simulated
- Some edge cases may not be covered

For comprehensive testing, use a real Hevy API key.

## Switching to Production

To use the server with real data:

1. Obtain an API key from https://hevyapp.com/api-key
2. Set the environment variable:
   ```bash
   export HEVY_API_KEY="your_real_api_key_here"
   ```
3. Restart the server

The server will automatically detect the real API key and make actual API calls.

## Logging in Test Mode

When TEST_KEY is active, you'll see this log message:

```
INFO - Running in TEST MODE with mock data
```

All subsequent API calls will log:

```
DEBUG - Returning mock data for /v1/workouts
```

This helps distinguish between test and production modes.
