import csv
import json
import logging
import os
import urllib.parse
from typing import Dict, Any

import boto3

# Configure Logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
s3_client = boto3.client('s3')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Purpose: Read the uploaded students.csv file from S3 and return a parsed list of student dictionaries.
    
    Input: Step Functions execution event triggered by EventBridge (S3 Object Created).
           The event contains details about the S3 bucket and object key.
    
    Output: A dictionary containing a list of student records under the key 'students'.
            This output is passed to the Step Function 'Map' state.
    """
    logger.info(f"Received event: {json.dumps(event)}")
    
    try:
        # Step Functions triggering from EventBridge usually wraps the payload in 'detail'
        if 'detail' in event and 'bucket' in event['detail'] and 'object' in event['detail']:
            bucket_name = event['detail']['bucket']['name']
            object_key = urllib.parse.unquote_plus(event['detail']['object']['key'])
        else:
            # Fallback for manual testing from Step Functions console
            bucket_name = os.environ.get('BUCKET_NAME')
            object_key = event.get('object_key', 'student-data/students.csv')
            
            if not bucket_name:
                 raise ValueError("BUCKET_NAME environment variable is not set and event structure is missing bucket details.")

        logger.info(f"Fetching S3 object from Bucket: {bucket_name}, Key: {object_key}")
        
        # Get the object from S3
        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        csv_content = response['Body'].read().decode('utf-8').splitlines()
        
        # Parse CSV content
        students = []
        csv_reader = csv.DictReader(csv_content)
        
        for row in csv_reader:
            # Clean and normalize the row data according to the exact CSV structure
            student_record = {
                "student_id": row.get("StudentID", "").strip(),
                "name": row.get("StudentName", "").strip(),
                "rank": row.get("Rank", "").strip(),
                "email": row.get("Email", "").strip(),
                "physics": row.get("Physics", "").strip(),
                "chemistry": row.get("Chemistry", "").strip(),
                "mathematics": row.get("Mathematics", "").strip(),
                "english": row.get("English", "").strip(),
                "computer": row.get("Computer", "").strip(),
                "total_marks": row.get("TotalMarks", "").strip(),
                "obtained_marks": row.get("ObtainedMarks", "").strip()
            }
            students.append(student_record)
            
        logger.info(f"Successfully parsed {len(students)} student records.")
        
        return {
            "students": students,
            "source_file": f"s3://{bucket_name}/{object_key}"
        }

    except Exception as e:
        logger.error(f"Error processing CSV from S3: {str(e)}", exc_info=True)
        raise e