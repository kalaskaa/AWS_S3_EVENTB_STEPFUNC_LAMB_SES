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
    Purpose: Upload the generated CSV string data to the S3 bucket.
    
    Input: Event payload containing the 'csv_data' string from GenerateOutputCSVLambda.
           
    Output: A dictionary containing the upload status and S3 location details.
            This is the final state for Branch 1 of the Parallel Processing block.
    """
    logger.info("Starting upload of processed CSV data to S3.")
    
    try:
        csv_data = event.get('csv_data')
        
        if not csv_data:
            raise ValueError("No 'csv_data' found in the event payload. Previous state may have failed.")
            
        bucket_name = os.environ.get('BUCKET_NAME')
        output_prefix = os.environ.get('OUTPUT_PREFIX', 'processed-data/processed_students.csv')
        
        if not bucket_name:
            raise ValueError("BUCKET_NAME environment variable is not set.")
            
        logger.info(f"Uploading file to s3://{bucket_name}/{output_prefix}")
        
        # Upload the CSV string to S3
        s3_client.put_object(
            Bucket=bucket_name,
            Key=output_prefix,
            Body=csv_data.encode('utf-8'),
            ContentType='text/csv'
        )
        
        logger.info("Successfully uploaded processed_students.csv to S3.")
        
        return {
            "status": "Success",
            "bucket": bucket_name,
            "key": output_prefix,
            "message": "CSV upload completed successfully."
        }
        
    except Exception as e:
        logger.error(f"Error uploading CSV to S3: {str(e)}", exc_info=True)
        raise e
