import logging
from typing import Dict, Any

# Configure Logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Purpose: Determine the scholarship percentage based on a student's rank.
    
    Input: A single student dictionary passed from the Step Functions 'Map' state.
           Expected keys: 'student_id', 'name', 'rank', 'email'.
           
    Output: The original student dictionary enriched with a 'scholarship_percentage' key.
            This output is evaluated by the Choice state to determine if an email should be sent.
    """
    logger.info(f"Processing student record: {event}")
    
    try:
        # Extract rank and ensure it is an integer
        rank_str = event.get('rank')
        
        if not rank_str:
            raise ValueError(f"Missing 'rank' in student record for student_id: {event.get('student_id')}")
            
        rank = int(rank_str)
        
        # Determine scholarship percentage strictly based on architecture diagram mapping
        if 1 <= rank <= 3:
            percentage = "95%"
        elif 4 <= rank <= 10:
            percentage = "80%"
        elif 11 <= rank <= 20:
            percentage = "60%"
        elif 21 <= rank <= 30:
            percentage = "50%"
        elif 31 <= rank <= 50:
            percentage = "40%"
        elif 51 <= rank <= 100:
            percentage = "20%"
        elif rank > 100:
            percentage = "5%"
        else:
            # Handle edge cases (e.g., negative or 0 rank)
            logger.warning(f"Invalid rank value ({rank}) encountered. Defaulting to 0%.")
            percentage = "0%"
            
        # Enrich the event with the calculated scholarship
        event['scholarship_percentage'] = percentage
        
        logger.info(f"Calculated scholarship for student {event.get('student_id')} (Rank {rank}): {percentage}")
        
        # Return the fully enriched event
        return event

    except ValueError as ve:
        logger.error(f"Value Error processing student: {str(ve)}", exc_info=True)
        raise ve
    except Exception as e:
        logger.error(f"Unexpected error determining scholarship: {str(e)}", exc_info=True)
        raise e
