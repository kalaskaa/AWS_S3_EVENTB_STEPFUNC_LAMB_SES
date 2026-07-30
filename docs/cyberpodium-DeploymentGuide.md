# Deployment Guide

## Overview
This guide explains how to deploy the CyberPodium scholarship processing stack into AWS using the provided CloudFormation template and build scripts.

## Prerequisites
Before deployment, confirm that the following are available:
- An AWS account with permissions to create S3 buckets, Lambda functions, Step Functions, EventBridge rules, IAM roles, and CloudWatch log groups.
- AWS CLI configured with a valid profile or credentials.
- Python 3.11 or later installed for local packaging and validation.
- An SES verified sender email address in the target AWS region.
- A deployment bucket that will hold the Lambda ZIP packages.

## Build the deployment artifacts
Run the packaging script from the repository root:

```bash
bash scripts/cyberpodium-build.sh
```

This creates ZIP files in the [scripts/artifacts](../scripts/artifacts) folder. Each artifact matches the Lambda function name and is ready for upload to the deployment bucket.

## Upload Lambda artifacts
Upload the generated artifacts to your deployment bucket:

```bash
aws s3 cp scripts/artifacts/cyberpodium-readcsv_lambda_function.zip s3://<code-bucket>/<artifact-prefix>/
aws s3 cp scripts/artifacts/cyberpodium-calculatescholarship_lambda_function.zip s3://<code-bucket>/<artifact-prefix>/
aws s3 cp scripts/artifacts/cyberpodium-sendemail_lambda_function.zip s3://<code-bucket>/<artifact-prefix>/
aws s3 cp scripts/artifacts/cyberpodium-generateoutputcsv_lambda_function.zip s3://<code-bucket>/<artifact-prefix>/
aws s3 cp scripts/artifacts/cyberpodium-uploadcsv_lambda_function.zip s3://<code-bucket>/<artifact-prefix>/
aws s3 cp scripts/artifacts/cyberpodium-generatesummary_lambda_function.zip s3://<code-bucket>/<artifact-prefix>/
aws s3 cp scripts/artifacts/cyberpodium-summaryreport_lambda_function.zip s3://<code-bucket>/<artifact-prefix>/
```

## Deploy the CloudFormation stack
Use the following deployment command:

```bash
aws cloudformation deploy \
  --template-file cloudformation/cyberpodium-scholarship-stack.yaml \
  --stack-name <stack-name> \
  --parameter-overrides \
    CodeBucketName=<code-bucket> \
    ArtifactPrefix=<artifact-prefix> \
    SenderEmail=<verified-sender-email> \
    BaseTuitionFee=<fee>
```

### Parameters
- CodeBucketName: The S3 bucket that stores the Lambda ZIP files.
- ArtifactPrefix: Optional folder prefix for the ZIP files. Leave empty if the files are stored at the root of the bucket.
- SenderEmail: The verified SES sender email used by the email Lambda.
- BaseTuitionFee: The base tuition fee used for scholarship savings calculations.

## Upload sample data
After deployment, upload the sample CSV into the newly created bucket. The workflow is triggered by S3 object creation events and uses the bucket notification configuration.

```bash
aws s3 cp sample-data/cyberpodium-students_sample_200.csv s3://cyberpodium-student-data-bucket/student-data/
```

## Verify the deployment
After deployment, confirm the following:
- The S3 bucket exists and contains the uploaded CSV.
- The Step Functions state machine is created and shows a successful execution.
- The Lambda functions have CloudWatch logs.
- The output files appear in the processed-data prefix of the bucket.

## Notes
- Ensure the sender email is verified in SES before sending emails.
- If email delivery fails, review the Lambda logs and SES configuration.
- For architecture context, see [docs/cyberpodium-Architecture.md](cyberpodium-Architecture.md).
