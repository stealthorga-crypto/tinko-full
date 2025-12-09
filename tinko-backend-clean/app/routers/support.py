from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel, EmailStr
from app.services.email_service import send_email
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class SupportTicket(BaseModel):
    name: str
    email: EmailStr
    subject: str = "Support Request"
    message: str

@router.post("/ticket")
async def create_support_ticket(ticket: SupportTicket, background_tasks: BackgroundTasks):
    """
    Submit a support ticket.
    Sends an email to the support team and a confirmation to the user.
    """
    try:
        # 1. Email to Support Team (contact@tinko.in)
        support_subject = f"Support: {ticket.subject} from {ticket.name}"
        support_text = f"""
        New support request:
        
        Name: {ticket.name}
        Email: {ticket.email}
        Subject: {ticket.subject}
        
        Message:
        {ticket.message}
        """
        support_html = f"""
        <div style="font-family: sans-serif; padding: 20px;">
            <h2>New Support Request</h2>
            <p><strong>Name:</strong> {ticket.name}</p>
            <p><strong>Email:</strong> {ticket.email}</p>
            <p><strong>Subject:</strong> {ticket.subject}</p>
            <hr>
            <h3>Message:</h3>
            <p style="white-space: pre-wrap;">{ticket.message}</p>
        </div>
        """
        
        # Send to admin (contact@tinko.in)
        await send_email(
            to_email="contact@tinko.in",
            subject=support_subject,
            text=support_text,
            html=support_html,
            background=True
        )

        # 2. Confirmation Email to User
        user_subject = "We received your support request - Tinko"
        user_text = f"""
        Hi {ticket.name.split(' ')[0]},
        
        Thanks for reaching out! We've received your message and our team will get back to you shortly.
        
        Your message:
        "{ticket.message}"
        
        Best,
        The Tinko Team
        """
        user_html = f"""
        <div style="font-family: sans-serif; padding: 20px;">
            <h2 style="color: #DE6B06;">Thanks for reaching out!</h2>
            <p>Hi {ticket.name.split(' ')[0]},</p>
            <p>We've received your message and our team will get back to you shortly.</p>
            <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
            <p style="color: #666; font-size: 14px;"><strong>Your message:</strong></p>
            <blockquote style="border-left: 3px solid #DE6B06; padding-left: 15px; color: #555;">
                {ticket.message}
            </blockquote>
            <br>
            <p>Best,<br>The Tinko Team</p>
        </div>
        """

        await send_email(
            to_email=ticket.email,
            subject=user_subject,
            text=user_text,
            html=user_html,
            background=True
        )

        return {"status": "success", "message": "Ticket created successfully"}

    except Exception as e:
        logger.error(f"Error creating support ticket: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit ticket")
