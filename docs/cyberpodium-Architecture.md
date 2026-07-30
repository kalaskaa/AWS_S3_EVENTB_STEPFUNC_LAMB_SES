# Architecture

CyberPodium uses a serverless, event-driven architecture to process scholarship applications from a student CSV upload. The workflow is triggered automatically when a new file is placed in an S3 bucket, and the processing is orchestrated by AWS Step Functions.

## Architecture overview
The system is composed of the following core services:
- Amazon S3 for storing input CSV files and generated output artifacts.
- Amazon EventBridge for detecting new S3 objects and starting the workflow.
- AWS Step Functions for orchestrating the processing pipeline.
- AWS Lambda for the business logic and file transformation steps.
- Amazon SES for sending scholarship emails.
- Amazon CloudWatch Logs for monitoring and diagnostics.

![Architecture Diagram](architecture-diagram.svg)

![Step Functions Workflow](../architecture/Stepfunction.png)

## End-to-end workflow
1. A user uploads a CSV file containing student information to the S3 input location.
2. EventBridge detects the object creation event.
3. The EventBridge rule starts the Step Functions state machine.
4. The first Lambda function reads the CSV and converts it into structured student records.
5. A Map state processes each student record in parallel and calculates a scholarship percentage.
6. A Choice state decides whether an email should be sent based on the presence of a valid email address.
7. If applicable, SES sends a personalized scholarship email.
8. Parallel branches generate both a processed CSV file and a JSON summary report.
9. Both artifacts are stored back in S3 for review and auditing.

## Component responsibilities
### Amazon S3
- Stores the input CSV files.
- Stores the generated output files in the processed-data prefix.
- Enables S3 EventBridge notifications for workflow automation.

### EventBridge Rule
- Watches for S3 object creation events.
- Starts the Step Functions workflow when a qualifying CSV is uploaded.

### Step Functions state machine
- Coordinates the full workflow.
- Uses a Pass state to initialize the execution.
- Uses a Map state to process multiple students.
- Uses a Choice state for email decision logic.
- Uses Parallel branches to generate output artifacts simultaneously.

### Lambda functions
- ReadCSV Lambda: Reads the uploaded CSV from S3 and returns structured student data.
- CalculateScholarship Lambda: Applies the scholarship rules based on rank.
- SendEmail Lambda: Sends the HTML scholarship email through SES.
- GenerateOutputCSV Lambda: Builds the processed CSV report.
- UploadCSVToS3 Lambda: Writes the CSV report to S3.
- GenerateSummary Lambda: Builds the summary metrics.
- SummaryReport Lambda: Writes the summary JSON to S3.

## Design principles
- Loose coupling between components through event-driven orchestration.
- Clear separation of responsibilities across Lambda functions.
- Reusable infrastructure defined in CloudFormation.
- Built-in observability with logs and Step Functions execution history.
- Support for retry and error handling in the email step.

## Output artifacts
- Processed student CSV: processed-data/processed_students.csv
- Summary report JSON: processed-data/summary-report.json
