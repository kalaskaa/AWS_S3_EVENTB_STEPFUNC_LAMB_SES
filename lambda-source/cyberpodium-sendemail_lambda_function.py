import json
import logging
import os
from typing import Dict, Any

import boto3
from botocore.exceptions import ClientError

# Configure Logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS SES Client
ses_client = boto3.client('ses')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Purpose: Send a graphical/HTML scholarship notification email to the student using AWS SES.
    
    Input: A single student dictionary passed from the Choice state (Email Available? -> YES).
           Expected keys include marks, rank, email, and scholarship_percentage.
           
    Output: Returns a success status message. If it fails, raises an exception 
            which triggers the Step Function Retry/Catch blocks.
    """
    logger.info(f"Preparing to send HTML email for event: {json.dumps(event)}")
    
    try:
        # Extract basic info
        student_name = event.get('name', 'Student')
        recipient_email = event.get('email')
        rank = event.get('rank', 'N/A')
        scholarship_percentage_str = event.get('scholarship_percentage', '0%')
        
        # Extract marks
        physics = event.get('physics', '0')
        chemistry = event.get('chemistry', '0')
        mathematics = event.get('mathematics', '0')
        english = event.get('english', '0')
        computer = event.get('computer', '0')
        obtained_marks = event.get('obtained_marks', '0')
        total_marks = event.get('total_marks', '500')
        
        # Environment Variables
        sender_email = os.environ.get('SENDER_EMAIL')
        base_tuition_fee_str = os.environ.get('BASE_TUITION_FEE', '100000')
        
        if not sender_email:
            raise ValueError("SENDER_EMAIL environment variable is missing.")
        if not recipient_email:
            raise ValueError("Recipient email is missing from the event payload.")
            
        # Calculate Savings
        try:
            base_fee = float(base_tuition_fee_str)
            # Remove '%' and calculate percentage
            percentage_val = float(scholarship_percentage_str.replace('%', '').strip())
            total_savings = base_fee * (percentage_val / 100.0)
        except ValueError as e:
            logger.warning(f"Failed to calculate savings properly: {str(e)}")
            total_savings = 0.0

        # Construct HTML Email content
        subject = f"Congratulations {student_name}! Your CyberPodium Scholarship Results"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
          body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; line-height: 1.6; }}
          .container {{ max-width: 600px; margin: 0 auto; border: 1px solid #e0e0e0; padding: 0; border-radius: 8px; overflow: hidden; }}
          .header {{ background-color: #0052cc; color: white; padding: 20px; text-align: center; }}
          .header h2 {{ margin: 0; font-size: 24px; }}
          .content {{ padding: 20px; }}
          table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
          th, td {{ padding: 12px; border: 1px solid #e0e0e0; text-align: center; }}
          th {{ background-color: #f4f5f7; color: #333; }}
          .subject-col {{ text-align: left; font-weight: bold; }}
          .highlight {{ background-color: #e3fcef; padding: 20px; border-left: 6px solid #36b37e; margin: 20px 0; border-radius: 4px; }}
          .highlight h3 {{ margin-top: 0; color: #006644; }}
          .highlight p {{ margin: 5px 0; font-size: 16px; }}
          .disclaimer {{ font-size: 12px; color: #6b778c; margin-top: 30px; border-top: 1px solid #e0e0e0; padding-top: 15px; }}
        </style>
        </head>
        <body>
          <div class="container">
            <div class="header">
              <h2>CyberPodium Scholarship Results</h2>
            </div>
            <div class="content">
                <p>Dear <strong>{student_name}</strong>,</p>
                <p>Congratulations! We are thrilled to share your examination results and scholarship award details with you.</p>
                
                <h3>Academic Performance</h3>
                <table>
                  <tr><th class="subject-col">Subject</th><th>Marks Obtained</th></tr>
                  <tr><td class="subject-col">Physics</td><td>{physics}</td></tr>
                  <tr><td class="subject-col">Chemistry</td><td>{chemistry}</td></tr>
                  <tr><td class="subject-col">Mathematics</td><td>{mathematics}</td></tr>
                  <tr><td class="subject-col">English</td><td>{english}</td></tr>
                  <tr><td class="subject-col">Computer</td><td>{computer}</td></tr>
                  <tr style="font-weight: bold; background-color: #fafbfc;">
                    <td class="subject-col">Total Score</td>
                    <td>{obtained_marks} / {total_marks}</td>
                  </tr>
                </table>

                <div class="highlight">
                  <h3>Scholarship Award</h3>
                  <p><strong>All India Rank:</strong> {rank}</p>
                  <p><strong>Scholarship Awarded:</strong> {scholarship_percentage_str}</p>
                  <p><strong>Total Savings on Tuition:</strong> &#8377;{total_savings:,.2f}</p>
                </div>

                <p class="disclaimer">
                  <strong>Important Note:</strong> The scholarship percentage and total savings calculated above apply strictly to the <strong>Tuition Fee</strong> only. Standard university pricing for Hostel accommodation, Examination Fees, and other auxiliary charges are excluded from this scholarship and must be paid separately as per university regulations.
                </p>
                
                <p>Best Regards,<br><strong>The CyberPodium Team</strong></p>
            </div>
          </div>
        </body>
        </html>
        """
                     
        # Send Email via SES
        logger.info(f"Sending HTML email from {sender_email} to {recipient_email}")
        
        response = ses_client.send_email(
            Source=sender_email,
            Destination={
                'ToAddresses': [recipient_email]
            },
            Message={
                'Subject': {
                    'Data': subject,
                    'Charset': 'UTF-8'
                },
                'Body': {
                    'Html': {
                        'Data': html_body,
                        'Charset': 'UTF-8'
                    }
                }
            }
        )
        
        logger.info(f"Email sent successfully. Message ID: {response.get('MessageId')}")
        
        return {
            "status": "Success",
            "message": f"HTML Email sent to {recipient_email}",
            "message_id": response.get('MessageId')
        }
        
    except ClientError as e:
        error_message = e.response['Error']['Message']
        logger.error(f"SES ClientError: {error_message}", exc_info=True)
        # Raising exception to trigger Step Functions Retry/Catch mechanism
        raise Exception(f"Failed to send email via SES: {error_message}")
    except Exception as e:
        logger.error(f"Unexpected error in SendEmailLambda: {str(e)}", exc_info=True)
        raise e
