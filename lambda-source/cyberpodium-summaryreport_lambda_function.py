import json
import logging
import os
from typing import Dict, Any

import boto3

# Configure Logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS S3 Client
s3_client = boto3.client('s3')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Purpose: Upload the generated JSON summary report to the S3 bucket.
    
    Input: Event payload containing 'summary_data' from GenerateSummaryLambda.
           
    Output: A dictionary containing the upload status and S3 location details.
            This is the final state for Branch 2 of the Parallel Processing block.
    """
    logger.info("Starting upload of summary report to S3.")
    
    try:
        summary_data = event.get('summary_data')
        
        if not summary_data:
            raise ValueError("No 'summary_data' found in the event payload.")
            
        bucket_name = os.environ.get('BUCKET_NAME')
        report_prefix = os.environ.get('REPORT_PREFIX', 'processed-data/summary-report.json')
        
        if not bucket_name:
            raise ValueError("BUCKET_NAME environment variable is not set.")
            
        logger.info(f"Uploading summary report to s3://{bucket_name}/{report_prefix}")
        
        # Serialize the summary data to a formatted JSON string
        json_body = json.dumps(summary_data, indent=4)
        
        # Upload the JSON string to S3
        s3_client.put_object(
            Bucket=bucket_name,
            Key=report_prefix,
            Body=json_body.encode('utf-8'),
            ContentType='application/json'
        )
        
        logger.info("Successfully uploaded summary-report.json to S3.")
        
        return {
            "status": "Success",
            "bucket": bucket_name,
            "key": report_prefix,
            "message": "Summary report upload completed successfully."
        }
        
    except Exception as e:
        logger.error(f"Error uploading summary report to S3: {str(e)}", exc_info=True)
        raise e
