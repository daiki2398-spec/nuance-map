import logging
import asyncio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NotificationService:
    @staticmethod
    async def send_notification(user_id: str, title: str, body: str, data: dict = None):
        """
        Sends a notification to the user.
        For MVP, this logs to console and mimics an external push service.
        """
        # In production, look up user's FCM token from DB
        # token = await get_user_fcm_token(user_id)
        
        logger.info(f"notification_service: Sending to {user_id}")
        logger.info(f"notification_service: [TITLE] {title}")
        logger.info(f"notification_service: [BODY] {body}")
        
        # Simulate network latency
        # await asyncio.sleep(0.1) 
        
        return True

    @staticmethod
    async def check_and_alert(user_settings: dict, analysis_result: dict, symbol: str):
        """
        evaluates if a notification should be fired based on user settings.
        """
        if not user_settings.get('notification_enabled', False):
            return
            
        score = analysis_result.get('score', 0)
        risk = analysis_result.get('security', {}).get('high_risk', False)
        honeypot = analysis_result.get('security', {}).get('is_honeypot', False)
        
        # Alert on High Score (Opportunity)
        if score >= 60:
             await NotificationService.send_notification(
                 user_id="demo_user",
                 title=f"🚀 {symbol} Pump Alert! (Score: {score})",
                 body=f"Reasons: {', '.join(analysis_result.get('reasons', [])[:2])}"
             )
             
        # Alert on Risk (Safety) - If user enables safety alerts
        if risk or honeypot:
             await NotificationService.send_notification(
                 user_id="demo_user",
                 title=f"🚨 {symbol} Risk Alert!",
                 body="Potential Scam/Honeypot detected. Exercise caution."
             )
