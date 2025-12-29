"""
Expense splitting models for Smart Expense Manager.
MongoEngine models for splitting expenses, settlements, and group management.
"""

from datetime import datetime
from decimal import Decimal
from mongoengine import (
    Document, EmbeddedDocument, StringField, EmailField,
    BooleanField, DateTimeField, FileField, ReferenceField,
    ListField, EmbeddedDocumentField, IntField, DecimalField,
    DictField, FloatField
)
from utils.validators import validate_positive_amount, validate_phone_number
from utils.constants import SPLIT_TYPES, SPLIT_STATUS


class SplitParticipant(EmbeddedDocument):
    """Embedded document for split participants."""
    
    # Participant Identity
    user = ReferenceField('UserProfile')  # If participant is an app user
    contact = ReferenceField('Contact')  # If participant is from contacts
    
    # Manual contact info (for non-app users)
    name = StringField(max_length=100)
    phone = StringField(max_length=15, validation=validate_phone_number)
    email = EmailField()
    
    # Split Details
    amount_owed = DecimalField(
        required=True, 
        precision=2, 
        min_value=Decimal('0.01'),
        validation=validate_positive_amount
    )
    amount_paid = DecimalField(precision=2, default=Decimal('0.00'))
    percentage = FloatField(min_value=0, max_value=100)  # For percentage splits
    
    # Status
    status = StringField(
        choices=SPLIT_STATUS,
        default='pending'
    )
    is_settled = BooleanField(default=False)
    
    # Notifications
    invitation_sent = BooleanField(default=False)
    reminder_count = IntField(default=0)
    last_reminder_sent = DateTimeField()
    
    # Timestamps
    invited_at = DateTimeField(default=datetime.utcnow)
    responded_at = DateTimeField()
    settled_at = DateTimeField()
    
    def get_display_name(self):
        """Get display name for participant."""
        if self.user:
            return self.user.get_display_name()
        elif self.contact:
            return self.contact.get_display_name()
        else:
            return self.name or 'Unknown'
    
    def get_contact_method(self):
        """Get primary contact method."""
        if self.user:
            return self.user.email
        elif self.contact:
            return self.contact.get_contact_method()
        else:
            return self.phone or self.email
    
    def get_remaining_amount(self):
        """Get remaining amount to be paid."""
        return max(Decimal('0.00'), self.amount_owed - self.amount_paid)
    
    def is_fully_paid(self):
        """Check if participant has paid their full share."""
        return self.amount_paid >= self.amount_owed
    
    def make_payment(self, amount):
        """Record a payment from this participant."""
        self.amount_paid += Decimal(str(amount))
        if self.is_fully_paid():
            self.is_settled = True
            self.settled_at = datetime.utcnow()
            self.status = 'settled'


class SplitExpense(Document):
    """Main document for split expenses."""
    
    # Basic Information
    expense = ReferenceField('Expense', required=True)
    total_amount = DecimalField(
        required=True,
        precision=2,
        min_value=Decimal('0.01'),
        validation=validate_positive_amount
    )
    
    # Split Configuration
    created_by = ReferenceField('UserProfile', required=True)
    split_type = StringField(
        choices=SPLIT_TYPES,
        default='equal'
    )
    
    # Description and Notes
    title = StringField(max_length=100)
    description = StringField(max_length=300)
    split_notes = StringField(max_length=500)
    
    # Participants
    participants = ListField(EmbeddedDocumentField(SplitParticipant))
    participant_count = IntField(default=0)
    
    # Settlement Status
    is_settled = BooleanField(default=False)
    total_paid = DecimalField(precision=2, default=Decimal('0.00'))
    settlement_deadline = DateTimeField()
    
    # Group Information (for group expenses)
    group = ReferenceField('ExpenseGroup')
    is_group_expense = BooleanField(default=False)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    settled_at = DateTimeField()
    
    # Currency (for future multi-currency support)
    currency = StringField(max_length=3, default='INR')
    
    # Indexing
    meta = {
        'collection': 'split_expenses',
        'indexes': [
            'expense',
            'created_by',
            ('created_by', 'created_at'),
            'is_settled',
            'group',
            'settlement_deadline',
            'created_at',
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update counters and status."""
        self.updated_at = datetime.utcnow()
        self.participant_count = len(self.participants)
        
        # Update settlement status
        self.update_settlement_status()
        
        super().save(*args, **kwargs)
    
    def add_participant(self, participant_data):
        """Add a participant to the split."""
        participant = SplitParticipant(**participant_data)
        self.participants.append(participant)
        self.recalculate_split()
    
    def remove_participant(self, participant_index):
        """Remove a participant from the split."""
        if 0 <= participant_index < len(self.participants):
            self.participants.pop(participant_index)
            self.recalculate_split()
    
    def recalculate_split(self):
        """Recalculate split amounts based on split type."""
        if not self.participants:
            return
        
        if self.split_type == 'equal':
            amount_per_person = self.total_amount / Decimal(len(self.participants))
            for participant in self.participants:
                participant.amount_owed = amount_per_person
        
        elif self.split_type == 'percentage':
            total_percentage = sum(p.percentage or 0 for p in self.participants)
            if total_percentage == 100:
                for participant in self.participants:
                    if participant.percentage:
                        participant.amount_owed = (self.total_amount * Decimal(participant.percentage)) / Decimal(100)
        
        # For custom splits, amounts are set manually
        self.save()
    
    def get_remaining_amount(self):
        """Get total remaining amount to be collected."""
        return max(Decimal('0.00'), self.total_amount - self.total_paid)
    
    def get_settlement_percentage(self):
        """Get percentage of amount settled."""
        if self.total_amount == 0:
            return 0
        return min(100, (float(self.total_paid) / float(self.total_amount)) * 100)
    
    def update_settlement_status(self):
        """Update settlement status and totals."""
        self.total_paid = sum(p.amount_paid for p in self.participants)
        
        # Check if fully settled
        all_settled = all(p.is_settled for p in self.participants)
        if all_settled and not self.is_settled:
            self.is_settled = True
            self.settled_at = datetime.utcnow()
        elif not all_settled and self.is_settled:
            self.is_settled = False
            self.settled_at = None
    
    def send_invitations(self):
        """Send invitations to all participants."""
        from apps.core.models import Notification
        from apps.core.utils import send_notification_email
        
        for participant in self.participants:
            if not participant.invitation_sent:
                # Create notification for app users
                if participant.user:
                    notification = Notification(
                        user=participant.user,
                        title=f"Expense Split Request",
                        message=f"{self.created_by.get_display_name()} wants to split ₹{self.total_amount:.2f} for {self.expense.description}",
                        notification_type='split_request',
                        priority='medium',
                        related_object_id=str(self.id),
                        related_object_type='SplitExpense',
                        action_url=f'/splitting/request/{self.id}/',
                        action_text='View Split'
                    )
                    notification.save()
                
                # Send email invitation
                self.send_invitation_email(participant)
                participant.invitation_sent = True
        
        self.save()
    
    def send_invitation_email(self, participant):
        """Send email invitation to participant."""
        from apps.core.utils import send_notification_email
        
        recipient_email = participant.get_contact_method()
        if not recipient_email or '@' not in recipient_email:
            return False
        
        context = {
            'split_expense': self,
            'participant': participant,
            'creator': self.created_by,
            'expense': self.expense
        }
        
        return send_notification_email(
            recipient_email,
            f"Split Request: {self.expense.description}",
            'emails/split_invitation.html',
            context
        )
    
    def send_reminders(self):
        """Send reminders to unsettled participants."""
        from apps.core.models import Notification
        
        for participant in self.participants:
            if not participant.is_settled:
                # Create reminder notification
                if participant.user:
                    notification = Notification(
                        user=participant.user,
                        title=f"Payment Reminder",
                        message=f"Reminder: You owe ₹{participant.get_remaining_amount():.2f} for {self.expense.description}",
                        notification_type='settlement_reminder',
                        priority='medium',
                        related_object_id=str(self.id),
                        related_object_type='SplitExpense'
                    )
                    notification.save()
                
                participant.reminder_count += 1
                participant.last_reminder_sent = datetime.utcnow()
        
        self.save()
    
    def record_payment(self, participant_index, amount, payment_method='cash', notes=''):
        """Record a payment from a participant."""
        if 0 <= participant_index < len(self.participants):
            participant = self.participants[participant_index]
            participant.make_payment(amount)
            
            # Create payment record
            payment = SplitPayment(
                split_expense=self,
                participant_name=participant.get_display_name(),
                amount=Decimal(str(amount)),
                payment_method=payment_method,
                notes=notes,
                recorded_by=self.created_by
            )
            payment.save()
            
            self.save()
            return payment
        
        return None
    
    def get_unsettled_participants(self):
        """Get list of participants who haven't settled their share."""
        return [p for p in self.participants if not p.is_settled]
    
    def get_settled_participants(self):
        """Get list of participants who have settled their share."""
        return [p for p in self.participants if p.is_settled]
    
    def __str__(self):
        return f"Split: {self.expense.description} - ₹{self.total_amount}"


class SplitPayment(Document):
    """Payment records for split expenses."""
    
    split_expense = ReferenceField('SplitExpense', required=True)
    participant_name = StringField(required=True, max_length=100)
    
    # Payment Details
    amount = DecimalField(
        required=True,
        precision=2,
        min_value=Decimal('0.01'),
        validation=validate_positive_amount
    )
    payment_method = StringField(
        max_length=20,
        choices=[
            ('cash', 'Cash'),
            ('upi', 'UPI'),
            ('bank_transfer', 'Bank Transfer'),
            ('card', 'Card'),
            ('wallet', 'Digital Wallet'),
            ('other', 'Other')
        ],
        default='cash'
    )
    
    # Transaction Details
    transaction_id = StringField(max_length=100)  # UPI/Bank transaction ID
    reference_number = StringField(max_length=50)
    notes = StringField(max_length=200)
    
    # Status
    is_verified = BooleanField(default=True)
    verification_notes = StringField(max_length=200)
    
    # Metadata
    recorded_by = ReferenceField('UserProfile', required=True)
    recorded_at = DateTimeField(default=datetime.utcnow)
    payment_date = DateTimeField(default=datetime.utcnow)
    
    # Currency
    currency = StringField(max_length=3, default='INR')
    
    # Indexing
    meta = {
        'collection': 'split_payments',
        'indexes': [
            'split_expense',
            'recorded_by',
            'payment_date',
            'transaction_id',
            'recorded_at',
        ]
    }
    
    def __str__(self):
        return f"Payment: {self.participant_name} - ₹{self.amount}"


class ExpenseGroup(Document):
    """Groups for managing related expenses and participants."""
    
    # Basic Information
    name = StringField(required=True, max_length=100)
    description = StringField(max_length=300)
    
    # Group Management
    created_by = ReferenceField('UserProfile', required=True)
    members = ListField(ReferenceField('UserProfile'))
    member_count = IntField(default=0)
    
    # Group Settings
    is_active = BooleanField(default=True)
    is_private = BooleanField(default=True)
    join_code = StringField(max_length=10, unique=True)  # For joining groups
    
    # Group Image
    group_image = FileField()  # GridFS for group images
    
    # Statistics
    total_expenses = IntField(default=0)
    total_amount = DecimalField(precision=2, default=Decimal('0.00'))
    pending_settlements = DecimalField(precision=2, default=Decimal('0.00'))
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    last_activity = DateTimeField(default=datetime.utcnow)
    
    # Indexing
    meta = {
        'collection': 'expense_groups',
        'indexes': [
            'created_by',
            'join_code',
            'is_active',
            'created_at',
            'last_activity',
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update counters."""
        self.member_count = len(self.members)
        self.updated_at = datetime.utcnow()
        
        # Generate join code if not exists
        if not self.join_code:
            self.join_code = self.generate_join_code()
        
        super().save(*args, **kwargs)
    
    def generate_join_code(self):
        """Generate unique join code for the group."""
        import random
        import string
        
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if not ExpenseGroup.objects(join_code=code).first():
                return code
    
    def add_member(self, user):
        """Add a member to the group."""
        if user not in self.members:
            self.members.append(user)
            self.update_activity()
            self.save()
            return True
        return False
    
    def remove_member(self, user):
        """Remove a member from the group."""
        if user in self.members:
            self.members.remove(user)
            self.update_activity()
            self.save()
            return True
        return False
    
    def is_member(self, user):
        """Check if user is a member of the group."""
        return user in self.members or user == self.created_by
    
    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.utcnow()
    
    def update_statistics(self):
        """Update group statistics."""
        # Get all split expenses for this group
        split_expenses = SplitExpense.objects(group=self)
        
        self.total_expenses = len(split_expenses)
        self.total_amount = sum(se.total_amount for se in split_expenses)
        self.pending_settlements = sum(se.get_remaining_amount() for se in split_expenses)
        
        self.save()
    
    def get_member_balance(self, user):
        """Get net balance for a member (what they owe or are owed)."""
        # This would involve complex calculations across all group expenses
        # For now, return 0 - implement based on business logic
        return Decimal('0.00')
    
    def get_recent_expenses(self, limit=10):
        """Get recent split expenses for this group."""
        return SplitExpense.objects(group=self).order_by('-created_at').limit(limit)
    
    def __str__(self):
        return f"Group: {self.name} ({self.member_count} members)"


class Settlement(Document):
    """Settlement records between users."""
    
    # Parties involved
    payer = ReferenceField('UserProfile', required=True)  # Who paid
    payee = ReferenceField('UserProfile', required=True)  # Who received
    
    # Settlement Details
    amount = DecimalField(
        required=True,
        precision=2,
        min_value=Decimal('0.01'),
        validation=validate_positive_amount
    )
    description = StringField(max_length=200)
    
    # Related Split Expenses
    related_splits = ListField(ReferenceField('SplitExpense'))
    
    # Settlement Method
    settlement_method = StringField(
        max_length=20,
        choices=[
            ('cash', 'Cash'),
            ('upi', 'UPI'),
            ('bank_transfer', 'Bank Transfer'),
            ('card', 'Card'),
            ('wallet', 'Digital Wallet'),
            ('adjustment', 'Balance Adjustment'),
            ('other', 'Other')
        ],
        default='cash'
    )
    
    # Transaction Details
    transaction_id = StringField(max_length=100)
    reference_number = StringField(max_length=50)
    notes = StringField(max_length=300)
    
    # Status
    is_confirmed = BooleanField(default=False)
    confirmed_by = ReferenceField('UserProfile')
    confirmation_notes = StringField(max_length=200)
    
    # Metadata
    created_at = DateTimeField(default=datetime.utcnow)
    settlement_date = DateTimeField(default=datetime.utcnow)
    confirmed_at = DateTimeField()
    
    # Currency
    currency = StringField(max_length=3, default='INR')
    
    # Indexing
    meta = {
        'collection': 'settlements',
        'indexes': [
            'payer',
            'payee',
            ('payer', 'payee'),
            'settlement_date',
            'is_confirmed',
            'created_at',
        ]
    }
    
    def confirm_settlement(self, confirmed_by, notes=''):
        """Confirm the settlement."""
        self.is_confirmed = True
        self.confirmed_by = confirmed_by
        self.confirmed_at = datetime.utcnow()
        if notes:
            self.confirmation_notes = notes
        self.save()
    
    def __str__(self):
        return f"Settlement: {self.payer.username} → {self.payee.username} (₹{self.amount})"