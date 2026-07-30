# Troubleshooting

## Common issues and solutions

### 1. CloudFormation deployment fails
Possible causes:
- The deployment bucket name or artifact prefix is incorrect.
- The SES sender email is not verified in the target region.
- The deployment user lacks permissions for IAM, Lambda, Step Functions, S3, EventBridge, and CloudWatch.

Recommended checks:
- Review the CloudFormation events for the failed resource.
- Verify the values passed to the stack parameters.
- Confirm that the deployment role has the necessary permissions.

### 2. EventBridge does not trigger the workflow
Possible causes:
- The uploaded object is not under the expected bucket or prefix.
- The S3 bucket notification configuration is not enabled.
- The EventBridge rule target is missing or the IAM role cannot start the Step Functions execution.

Recommended checks:
- Confirm the uploaded file is placed in the expected S3 location.
- Check the EventBridge rule in the AWS console.
- Review the EventBridge role policy to ensure it can start the Step Functions state machine.

### 3. Lambda execution fails
Possible causes:
- The Lambda ZIP artifact is not present in the deployment bucket.
- The handler name does not match the deployed file.
- The Lambda role lacks permission to read or write S3 or send SES emails.

Recommended checks:
- Open the Lambda function in AWS and inspect the execution log group.
- Verify that the function code was deployed correctly.
- Check the environment variables such as BUCKET_NAME and SENDER_EMAIL.

### 4. SES email delivery fails
Possible causes:
- The sender address is not verified.
- The account is still in the SES sandbox.
- The recipient email address is not approved for sandbox testing.

Recommended checks:
- Verify the SES sender in the AWS console.
- Confirm the recipient email is allowed in the sandbox.
- Review the Lambda log for SES error details.

### 5. Output files are not created
Possible causes:
- The Step Functions execution failed before reaching the parallel output branches.
- The Lambda writing to S3 does not have permission to put objects.
- The S3 bucket policy or access settings block the write operation.

Recommended checks:
- Review the Step Functions execution history.
- Inspect the Lambda logs for the upload and summary functions.
- Confirm the bucket policy allows the Lambda role to write objects.

## Useful AWS console locations
- CloudFormation: stack events and resources
- Step Functions: execution history and state details
- Lambda: function logs and environment variables
- S3: uploaded files and generated outputs
- EventBridge: target and rule history
