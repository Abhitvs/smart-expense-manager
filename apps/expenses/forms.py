"""
Forms for expense management
"""
from django import forms
from django.core.validators import MinValueValidator
from mongoengine import ValidationError
from .models import Expense, ExpenseCategory, Budget, RecurringExpense

# Constants
PAYMENT_METHODS = [
    ('cash', 'Cash'),
    ('card', 'Debit/Credit Card'),
    ('upi', 'UPI'),
    ('wallet', 'Digital Wallet'),
    ('bank_transfer', 'Bank Transfer'),
    ('other', 'Other')
]

BUDGET_PERIODS = [
    ('monthly', 'Monthly'),
    ('quarterly', 'Quarterly'),
    ('yearly', 'Yearly')
]

FREQUENCY_CHOICES = [
    ('daily', 'Daily'),
    ('weekly', 'Weekly'),
    ('monthly', 'Monthly'),
    ('quarterly', 'Quarterly'),
    ('yearly', 'Yearly')
]


class ExpenseForm(forms.Form):
    """Form for creating and editing expenses"""
    
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter expense title',
            'required': True
        })
    )
    
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00',
            'step': '0.01',
            'min': '0.01',
            'required': True
        })
    )
    
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Optional description',
            'rows': 3
        })
    )
    
    category = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={
            'class': 'form-select',
            'required': True
        })
    )
    
    date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'required': True
        })
    )
    
    receipt_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    tags = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter tags separated by commas'
        })
    )
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHODS,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    location = forms.CharField(
        required=False,
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Where did you spend?'
        })
    )
    
    is_recurring = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Load categories for the user
        if user:
            categories = ExpenseCategory.objects(user=user)
            self.fields['category'].choices = [
                (str(cat.id), cat.name) for cat in categories
            ]
    
    def clean_tags(self):
        """Clean and process tags"""
        tags = self.cleaned_data.get('tags', '')
        if tags:
            # Split by comma and clean whitespace
            return [tag.strip() for tag in tags.split(',') if tag.strip()]
        return []
    
    def clean_amount(self):
        """Validate amount"""
        amount = self.cleaned_data.get('amount')
        if amount and amount <= 0:
            raise forms.ValidationError("Amount must be greater than 0")
        return amount


class ExpenseCategoryForm(forms.Form):
    """Form for creating and editing expense categories"""
    
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Category name',
            'required': True
        })
    )
    
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Optional description',
            'rows': 2
        })
    )
    
    color = forms.CharField(
        max_length=7,
        initial='#2C5F89',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'type': 'color',
            'required': True
        })
    )
    
    icon = forms.CharField(
        max_length=50,
        initial='fas fa-shopping-cart',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Font Awesome icon class'
        })
    )
    
    budget_limit = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00',
            'step': '0.01',
            'min': '0'
        })
    )


class BudgetForm(forms.Form):
    """Form for creating and editing budgets"""
    
    category = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={
            'class': 'form-select',
            'required': True
        })
    )
    
    monthly_limit = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00',
            'step': '0.01',
            'min': '0.01',
            'required': True
        })
    )
    
    month = forms.ChoiceField(
        choices=[
            (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
            (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
            (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')
        ],
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    year = forms.IntegerField(
        min_value=2020,
        max_value=2030,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '2020',
            'max': '2030'
        })
    )
    
    alert_threshold = forms.FloatField(
        initial=0.8,
        min_value=0.1,
        max_value=1.0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '0.1',
            'max': '1.0',
            'step': '0.1',
            'placeholder': '0.8'
        })
    )
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Set current year as default
        from datetime import datetime
        current_year = datetime.now().year
        current_month = datetime.now().month
        self.fields['year'].initial = current_year
        self.fields['month'].initial = current_month
        
        # Load categories for the user
        if user:
            categories = ExpenseCategory.objects(user=user)
            self.fields['category'].choices = [
                (str(cat.id), cat.name) for cat in categories
            ]


class RecurringExpenseForm(forms.Form):
    """Form for creating and editing recurring expenses"""
    
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Recurring expense title',
            'required': True
        })
    )
    
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00',
            'step': '0.01',
            'min': '0.01',
            'required': True
        })
    )
    
    category = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={
            'class': 'form-select',
            'required': True
        })
    )
    
    frequency = forms.ChoiceField(
        choices=FREQUENCY_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'required': True
        })
    )
    
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Optional description',
            'rows': 3
        })
    )
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHODS,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    auto_create = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Load categories for the user
        if user:
            categories = ExpenseCategory.objects(user=user)
            self.fields['category'].choices = [
                (str(cat.id), cat.name) for cat in categories
            ]


class ExpenseFilterForm(forms.Form):
    """Form for filtering expenses"""
    
    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    category = forms.ChoiceField(
        required=False,
        choices=[('', 'All Categories')],
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    payment_method = forms.ChoiceField(
        required=False,
        choices=[('', 'All Payment Methods')] + PAYMENT_METHODS,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    min_amount = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min amount',
            'step': '0.01',
            'min': '0'
        })
    )
    
    max_amount = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max amount',
            'step': '0.01',
            'min': '0'
        })
    )
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search expenses...'
        })
    )
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Load categories for the user
        if user:
            categories = ExpenseCategory.objects(user=user)
            self.fields['category'].choices = [('', 'All Categories')] + [
                (str(cat.id), cat.name) for cat in categories
            ]