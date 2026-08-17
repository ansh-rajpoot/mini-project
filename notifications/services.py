import logging
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from .models import Notification

logger = logging.getLogger(__name__)


class NotificationService:
    @staticmethod
    def send_notification(recipient, title, message, link_url='', notification_type=Notification.NotificationType.SYSTEM, send_email_alert=True):
        """
        Creates an in-app notification and optionally dispatches an email alert.
        """
        notif = Notification.objects.create(
            recipient=recipient,
            title=title,
            message=message,
            link_url=link_url,
            notification_type=notification_type
        )

        if send_email_alert and recipient.email:
            try:
                subject = f"[CampusTrack] {title}"
                body = f"""Hello {recipient.full_name},

{message}

Access CampusTrack Portal:
{link_url or 'http://127.0.0.1:8000/'}

Best Regards,
Training & Placement Cell
CampusTrack Portal
"""
                send_mail(
                    subject=subject,
                    message=body,
                    from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@campustrack.edu'),
                    recipient_list=[recipient.email],
                    fail_silently=True
                )
            except Exception as e:
                logger.warning(f"Failed to send email alert to {recipient.email}: {e}")

        return notif

    @classmethod
    def notify_new_opportunity(cls, opportunity, eligible_students):
        """
        Dispatches alerts to all eligible students when a new opportunity is published.
        """
        url = reverse('opportunities:detail', kwargs={'slug': opportunity.slug})
        for student in eligible_students:
            cls.send_notification(
                recipient=student.user,
                title=f"New Opportunity: {opportunity.company.name} — {opportunity.title}",
                message=f"You are eligible for {opportunity.title} at {opportunity.company.name}. Application deadline: {opportunity.application_deadline.strftime('%d %B %Y')}.",
                link_url=url,
                notification_type=Notification.NotificationType.OPPORTUNITY,
                send_email_alert=True
            )

    @classmethod
    def notify_application_stage_change(cls, application):
        """
        Dispatches alerts when an application progresses to a new stage.
        """
        url = reverse('applications:student_detail', kwargs={'pk': application.pk})
        status_label = application.get_status_display()
        message = f"Your application for {application.opportunity.title} at {application.opportunity.company.name} is now '{status_label}'."
        if application.stage_notes:
            message += f"\nNote from Placement Cell: {application.stage_notes}"
        if application.interview_scheduled_at:
            message += f"\nInterview Time: {application.interview_scheduled_at.strftime('%d %b %Y, %I:%M %p')}"
        if application.interview_link_or_venue:
            message += f"\nVenue / Link: {application.interview_link_or_venue}"

        cls.send_notification(
            recipient=application.student.user,
            title=f"Application Update: {application.opportunity.company.name} ({status_label})",
            message=message,
            link_url=url,
            notification_type=Notification.NotificationType.APPLICATION_STAGE,
            send_email_alert=True
        )

    @classmethod
    def notify_placement_verified(cls, placement_record):
        """
        Congratulates student on verified placement.
        """
        cls.send_notification(
            recipient=placement_record.student.user,
            title=f"🎉 Congratulations! Placement Verified at {placement_record.company.name}",
            message=f"Your placement offer for the role of {placement_record.role} at {placement_record.company.name} (₹{placement_record.package_lpa} LPA) has been officially verified by the Placement Cell!",
            link_url=reverse('students:dashboard'),
            notification_type=Notification.NotificationType.PLACEMENT,
            send_email_alert=True
        )
