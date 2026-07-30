import csv
import io
import logging
from typing import Dict, Any

# Configure Logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Purpose: Convert the array of processed students into a CSV formatted string.
    
    Input: Event payload containing the 'processed_students' array from the Map state.
           
    Output: A dictionary containing the raw CSV string data under the key 'csv_data'.
            This data is then passed to the UploadCSVToS3Lambda.
    """
    logger.info("Generating output CSV format for processed students.")
    
    try:
        processed_students = event.get('processed_students', [])
        
        if not processed_students:
            logger.warning("No processed students found in the input event.")
        
        # Use StringIO to build the CSV string in memory
        csv_buffer = io.StringIO()
        
        # Define CSV headers to match the expected output data
        fieldnames = [
            'student_id', 
            'name', 
            'rank', 
            'email', 
            'scholarship_percentage', 
            'notification_status'
        ]
        
        writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames)
        writer.writeheader()
        
        for student in processed_students:
            # Determine email notification status based on Map state output paths
            notification_status = "Unknown"
            if 'email_result' in student and student['email_result'].get('status') == 'Success':
                notification_status = "Email Sent"
            elif 'email_status' in student:
                # Captures both "No email address provided" and "Failed to send email after retries"
                notification_status = student['email_status']
            
            # Safely extract and write the row data
            writer.writerow({
                'student_id': student.get('student_id', ''),
                'name': student.get('name', ''),
                'rank': student.get('rank', ''),
                'email': student.get('email', ''),
                'scholarship_percentage': student.get('scholarship_percentage', ''),
                'notification_status': notification_status
            })
            
        csv_data = csv_buffer.getvalue()
        logger.info(f"Successfully generated CSV data ({len(processed_students)} records).")
        
        return {
            "csv_data": csv_data
        }
        
    except Exception as e:
        logger.error(f"Error generating output CSV data: {str(e)}", exc_info=True)
        raise e
