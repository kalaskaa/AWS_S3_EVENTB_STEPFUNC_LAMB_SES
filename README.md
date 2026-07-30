# CyberPodium Scholarship Processing

CyberPodium Scholarship Processing is a serverless AWS solution that automates scholarship processing for student records. A CSV file uploaded to Amazon S3 triggers an AWS Step Functions workflow that parses the file, calculates scholarship percentages, sends personalized emails through Amazon SES, and writes processed output files back to S3.

## What this solution does
- Accepts student data through an uploaded CSV file in S3.
- Starts a Step Functions workflow automatically through EventBridge.
- Parses and validates student records with Lambda functions.
- Applies scholarship rules based on rank.
- Sends HTML-based scholarship emails with SES.
- Produces both a processed CSV report and a JSON summary report in S3.

## Architecture at a glance
The solution uses a serverless orchestration pattern:
- Amazon S3 stores the input data and generated outputs.
- EventBridge watches for new S3 objects and triggers the workflow.
- AWS Step Functions orchestrates the multi-step processing pipeline.
- AWS Lambda performs each business function.
- Amazon SES delivers notification emails.
- Amazon CloudWatch stores logs for monitoring and troubleshooting.

![Architecture Diagram](docs/architecture-diagram.svg)

![Step Functions Workflow](architecture/Stepfunction.png)

## Main components
- [cloudformation/cyberpodium-scholarship-stack.yaml](cloudformation/cyberpodium-scholarship-stack.yaml): infrastructure and workflow definition.
- [lambda-source](lambda-source): Lambda implementation files.
- [sample-data/cyberpodium-students_sample_200.csv](sample-data/cyberpodium-students_sample_200.csv): sample student dataset.
- [output-sample](output-sample): example processed outputs.
- [deployment code](deployment%20code/artifacts/): packaging scripts for deployment.

## Documentation
- [docs/cyberpodium-Architecture.md](docs/cyberpodium-Architecture.md)
- [docs/cyberpodium-DeploymentGuide.md](docs/cyberpodium-DeploymentGuide.md)
- [docs/cyberpodium-DeveloperGuide.md](docs/cyberpodium-DeveloperGuide.md)
- [docs/cyberpodium-Troubleshooting.md](docs/cyberpodium-Troubleshooting.md)

## Deployment overview
1. Package the Lambda functions using the build scripts.
2. Upload the generated ZIP files to the deployment bucket.
3. Deploy the CloudFormation stack.
4. Upload a CSV file to the input location in S3.
5. Observe the workflow execution and generated output artifacts.

For full setup and deployment steps, see [docs/cyberpodium-DeploymentGuide.md](docs/cyberpodium-DeploymentGuide.md).
