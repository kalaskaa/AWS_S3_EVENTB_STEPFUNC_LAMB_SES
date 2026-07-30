import logging
from typing import Dict, Any
from collections import Counter

# Configure Logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Purpose: Generate a statistical summary of the processed student data.
    
    Input: Event payload containing the 'processed_students' array from the Map state.
           
    Output: A dictionary containing the aggregated summary metrics under 'summary_data'.
            This data is then passed to the SummaryReportLambda.
    """
    logger.info("Generating processing summary from student data.")
    
    try:
        processed_students = event.get('processed_students', [])
        
        if not processed_students:
            logger.warning("No processed students found in the input event.")
            return {
                "summary_data": {
                    "total_processed": 0,
                    "message": "No data to summarize."
                }
            }
        
        total_processed = len(processed_students)
        scholarship_counts = Counter()
        email_status_counts = Counter()
        
        for student in processed_students:
            # Aggregate scholarship percentages
            percentage = student.get('scholarship_percentage', 'Unknown')
            scholarship_counts[percentage] += 1
            
            # Aggregate email notification statuses
            if 'email_result' in student and student['email_result'].get('status') == 'Success':
                email_status_counts["Email Sent"] += 1
            elif 'email_status' in student:
                # Captures "No email address provided" and "Failed to send email after retries"
                email_status_counts[student['email_status']] += 1
            else:
                email_status_counts["Unknown Status"] += 1

        # Construct the final summary object
        summary_report = {
            "total_students_processed": total_processed,
            "scholarships_awarded": dict(scholarship_counts),
            "email_delivery_metrics": dict(email_status_counts)
        }
        
        logger.info(f"Summary generated successfully: {summary_report}")
        
        return {
            "summary_data": summary_report
        }
        
    except Exception as e:
        logger.error(f"Error generating summary data: {str(e)}", exc_info=True)
        raise e
