# Developer Guide

## Overview
This guide explains how the repository is structured and how each Lambda function and infrastructure resource fits together.

## Repository layout
- [cloudformation/cyberpodium-scholarship-stack.yaml](../cloudformation/cyberpodium-scholarship-stack.yaml): the CloudFormation template that provisions the S3 bucket, IAM roles, Lambda functions, Step Functions state machine, EventBridge rule, and CloudWatch log groups.
- [lambda-source](../lambda-source): Python implementations for the Lambda functions.
- [scripts](../scripts): packaging scripts for producing deployment ZIP files.
- [sample-data](../sample-data): sample student CSV data used for testing.
- [output-sample](../output-sample): sample output artifacts.

## Infrastructure resources
The CloudFormation stack creates these resources:
- CyberpodiumStudentDataBucket: the shared S3 bucket for input and output data.
- CyberpodiumLambdaRole: IAM role for Lambda execution.
- CyberpodiumStepFunctionRole: IAM role for Step Functions execution.
- CyberpodiumEventBridgeRole: IAM role that allows EventBridge to start the Step Functions workflow.
- CyberpodiumStepFunction: the orchestration workflow.
- CyberpodiumEventBridgeRule: the EventBridge rule that triggers on uploaded CSV files.

## Workflow implementation details
The Step Functions state machine is defined in [cloudformation/cyberpodium-scholarship-stack.yaml](../cloudformation/cyberpodium-scholarship-stack.yaml). Its flow is:
1. Initialize Workflow
2. ReadCSVLambda
3. Process Each Student with a Map state
4. CalculateScholarshipLambda for each student
5. Choice state for email availability
6. SendEmailLambda when a valid email exists
7. Parallel Processing with two branches:
   - GenerateOutputCSVLambda → UploadCSVToS3Lambda
   - GenerateSummaryLambda → SummaryReportLambda
8. Succeed Workflow Completed

## Lambda function reference
### ReadCSV Lambda
File: [lambda-source/cyberpodium-readcsv_lambda_function.py](../lambda-source/cyberpodium-readcsv_lambda_function.py)
- Reads the uploaded CSV file from S3.
- Parses the file into a list of student dictionaries.
- Returns the list under the students key for the Step Functions Map state.

### CalculateScholarship Lambda
File: [lambda-source/cyberpodium-calculatescholarship_lambda_function.py](../lambda-source/cyberpodium-calculatescholarship_lambda_function.py)
- Accepts a single student record.
- Converts the rank into a scholarship percentage using the defined business rules.
- Returns the enriched student record.

### SendEmail Lambda
File: [lambda-source/cyberpodium-sendemail_lambda_function.py](../lambda-source/cyberpodium-sendemail_lambda_function.py)
- Sends a personalized HTML email using SES.
- Requires SENDER_EMAIL and BASE_TUITION_FEE environment variables.
- Uses retries and a Catch block in the state machine for resilience.

### GenerateOutputCSV Lambda
File: [lambda-source/cyberpodium-generateoutputcsv_lambda_function.py](../lambda-source/cyberpodium-generateoutputcsv_lambda_function.py)
- Builds a CSV string from the processed student data.
- Prepares the content for the upload step.

### UploadCSVToS3 Lambda
File: [lambda-source/cyberpodium-uploadcsv_lambda_function.py](../lambda-source/cyberpodium-uploadcsv_lambda_function.py)
- Writes the processed CSV to the S3 bucket.
- Uses the processed-data/processed_students.csv key by default.

### GenerateSummary Lambda
File: [lambda-source/cyberpodium-generatesummary_lambda_function.py](../lambda-source/cyberpodium-generatesummary_lambda_function.py)
- Aggregates metrics from the processed students.
- Produces counts for scholarship percentages and email delivery status.

### SummaryReport Lambda
File: [lambda-source/cyberpodium-summaryreport_lambda_function.py](../lambda-source/cyberpodium-summaryreport_lambda_function.py)
- Writes the summary data as a JSON file to S3.
- Uses the processed-data/summary-report.json key by default.

## Build and packaging
The packaging script is [scripts/cyberpodium-build.sh](../scripts/cyberpodium-build.sh). It creates one ZIP file per Lambda source file under [scripts/artifacts](../scripts/artifacts).

## Testing and validation
To validate the solution locally:
1. Run the build script.
2. Deploy the stack using CloudFormation.
3. Upload a sample CSV.
4. Review the Step Functions execution history.
5. Inspect the generated files in S3.

## Notes
- The workflow is driven by S3 object creation events.
- The email step is optional; if no valid email is present, the workflow still completes and records the status.
- For deployment prerequisites and commands, see [docs/cyberpodium-DeploymentGuide.md](cyberpodium-DeploymentGuide.md).
