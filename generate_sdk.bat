@echo off
echo Generating Python SDK from OpenAPI specification...

REM Check if server is running
echo Checking if server is running...
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo Server is not running!
    echo Please start the server first with 'run.bat'
    echo The server should be available at http://localhost:8000
    pause
    exit /b 1
)

REM Check if openapi-generator-cli is installed
where java >nul 2>&1
if errorlevel 1 (
    echo Java is required but not found in PATH
    echo Please install Java to use OpenAPI Generator CLI
    pause
    exit /b 1
)

REM Download OpenAPI Generator CLI if not exists
if not exist "openapi-generator-cli.jar" (
    echo Downloading OpenAPI Generator CLI...
    curl -o openapi-generator-cli.jar https://repo1.maven.org/maven2/org/openapitools/openapi-generator-cli/7.0.1/openapi-generator-cli-7.0.1.jar
)

REM Create output directory
if exist "google_quiz_sdk" (
    echo Removing existing SDK directory...
    rmdir /s /q google_quiz_sdk
)

echo Generating Python SDK...
java -jar openapi-generator-cli.jar generate ^
    -i http://localhost:8000/openapi.json ^
    -g python ^
    -o google_quiz_sdk ^
    --package-name google_quiz_sdk ^
    --additional-properties=packageVersion=1.0.0,projectName=google-quiz-sdk

if errorlevel 1 (
    echo Failed to generate SDK
    pause
    exit /b 1
)

echo.
echo SDK generated successfully in 'google_quiz_sdk' directory!
echo.
echo To install the SDK:
echo   cd google_quiz_sdk
echo   pip install .
echo.
echo To use the SDK:
echo   from google_quiz_sdk import ApiClient, Configuration, QuizzesApi
echo.
pause