from django.db import models
from django.conf import settings


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        OPPORTUNITY = 'OPPORTUNITY', 'New Opportunity'
        APPLICATION_STAGE = 'APPLICATION_STAGE', 'Application Status Update'
        INTERVIEW = 'INTERVIEW', 'Interview Scheduled'
        PLACEMENT = 'PLACEMENT', 'Placement Verification'
        SYSTEM = 'SYSTEM', 'Campus Announcement'

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField('Title', max_length=200)
    message = models.TextField('Message')
    link_url = models.CharField('Target Link', max_length=255, blank=True)
    notification_type = models.CharField('Type', max_length=25, choices=NotificationType.choices, default=NotificationType.SYSTEM)
    is_read = models.BooleanField('Read', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"To: {self.recipient.email} - {self.title}"
