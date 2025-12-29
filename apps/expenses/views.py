from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.urls import reverse
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta
from bson import ObjectId
from mongoengine import Q

# --- START: Essential Imports for AI and Expense Logic (Moved to top) ---
import time
import re
import json
import io
import logging
from decimal import Decimal
import google.generativeai as genai
from PIL import Image
from dateutil import parser
from decouple import config

# Note: These imports assume the following structure exists in your project
from .models import Expense, ExpenseCategory, Budget, RecurringExpense, ItemizedExpense 
from .forms import ExpenseForm, ExpenseCategoryForm, BudgetForm, RecurringExpenseForm, ExpenseFilterForm
from apps.ai_engine.models import OCRResult, AICategorizationResult 
from apps.accounts.models import UserProfile 
from apps.core.models import Notification 

logger = logging.getLogger(__name__) # Initialize logger globally
# --- END: Essential Imports ---


def get_user_profile(request_user):
    """Helper function to get the actual UserProfile document from request.user"""
    if hasattr(request_user, 'mongo_user'):
        return request_user.mongo_user
    else:
        # Use first() method instead of objects to avoid linting errors
        return UserProfile.objects(username=request_user.username).first()


def update_budget_spending(expense, request=None):
    """Update budget spending and optionally push an immediate UI message.
    If request is provided, adds a Django message when near or over budget.
    """
    try:
        # Find budget for this category, month, and year
        budget = Budget.objects(
            user=expense.user,
            category=expense.category,
            month=expense.date.month,
            year=expense.date.year
        ).first()
        
        if budget:
            before_spent = float(budget.current_spent)
            budget.add_expense(expense.amount)
            after_spent = float(budget.current_spent)
            limit = float(budget.monthly_limit)
            percent = budget.get_spent_percentage()
            near = percent >= (budget.alert_threshold * 100)
            exceeded = after_spent > limit
            
            if request:
                from django.contrib import messages
                if exceeded:
                    over_by = after_spent - limit
                    messages.warning(
                        request,
                        f"Budget exceeded: You are over your {budget.category.name} budget by ₹{over_by:.2f} for {budget.get_month_name()} {budget.year}."
                    )
                elif near and (limit > 0) and (before_spent / limit) < budget.alert_threshold:
                    messages.info(
                        request,
                        f"Budget alert: You've used {percent:.1f}% of your {budget.category.name} budget for {budget.get_month_name()} {budget.year}."
                    )
                
    except Exception as e:
        # Log error but don't interrupt expense creation
        logger.error(f"Error updating budget for expense {getattr(expense, 'id', 'unknown')}: {str(e)}")


@login_required
def dashboard(request):
    """Main dashboard view"""
    # Get the actual UserProfile document from MongoDB
    user_profile = get_user_profile(request.user)
    if not user_profile:
        from django.contrib.auth import logout
        logout(request)
        return redirect('accounts:login')
    
    # Get recent expenses
    recent_expenses = Expense.objects(user=user_profile).order_by('-date')[:5]
    
    # Get this month's expenses
    today = datetime.now()
    start_of_month = today.replace(day=1)
    monthly_expenses = Expense.objects(
        user=user_profile,
        date__gte=start_of_month
    )
    
    # Calculate totals
    monthly_total = sum(expense.amount for expense in monthly_expenses)
    
    # Get categories with spending - Enhanced to use itemized expenses when available
    categories = ExpenseCategory.objects(user=user_profile, is_active=True)
    category_spending = {}
    
    # Calculate spending by category, prioritizing itemized expenses
    for expense in monthly_expenses:
        # Check if expense has itemized breakdown
        if hasattr(expense, 'itemized_expenses') and expense.itemized_expenses:
            # Use itemized expenses for more accurate categorization
            for itemized in expense.itemized_expenses:
                category_name = itemized.category.name
                if category_name in category_spending:
                    category_spending[category_name] += float(itemized.amount)
                else:
                    category_spending[category_name] = float(itemized.amount)
        else:
            # Fallback to overall expense category
            if expense.category:
                category_name = expense.category.name
                if category_name in category_spending:
                    category_spending[category_name] += float(expense.amount)
                else:
                    category_spending[category_name] = float(expense.amount)
    
    # Prepare spending trend data for the line chart (last 30 days)
    from datetime import timedelta
    thirty_days_ago = today - timedelta(days=30)
    recent_expenses_all = Expense.objects(
        user=user_profile,
        date__gte=thirty_days_ago
    ).order_by('date')
    
    # Group expenses by date
    daily_spending = {}
    for expense in recent_expenses_all:
        date_key = expense.date.strftime('%Y-%m-%d')
        if date_key in daily_spending:
            daily_spending[date_key] += float(expense.amount)
        else:
            daily_spending[date_key] = float(expense.amount)
    
    # Create data for the last 30 days (even days with no expenses)
    spending_trend_labels = []  # display labels (MM/DD)
    spending_trend_data = []    # numeric values per day
    spending_trend_iso_dates = []  # ISO dates YYYY-MM-DD to enable JS aggregation
    current_date = thirty_days_ago
    while current_date <= today:
        date_str = current_date.strftime('%Y-%m-%d')
        spending_trend_labels.append(current_date.strftime('%m/%d'))  # Display format
        spending_trend_data.append(daily_spending.get(date_str, 0))
        spending_trend_iso_dates.append(date_str)
        current_date += timedelta(days=1)
    
    spending_trend_data_json = {
        'labels': spending_trend_labels,
        'data': spending_trend_data,
        'iso_dates': spending_trend_iso_dates
    }
    
    # Prepare category chart data for the pie chart
    category_labels = list(category_spending.keys())
    category_data = list(category_spending.values())
    
    # Generate colors for the chart (using a simple color palette)
    colors = [
        '#2C5F89', '#4ECDC4', '#FF6B6B', '#45B7D1', '#96CEB4', 
        '#FECA57', '#FF9FF3', '#54A0FF', '#5F27CD', '#00D2D3',
        '#FF9F43', '#10AC84', '#EE5A24', '#0A3D62', '#3C40C6'
    ]
    # Repeat colors if we have more categories than colors
    category_colors = [colors[i % len(colors)] for i in range(len(category_labels))]
    
    category_chart_data = {
        'labels': category_labels,
        'data': category_data,
        'colors': category_colors
    }
    
    # Convert data to JSON strings for the template
    import json
    spending_trend_data_json_str = json.dumps(spending_trend_data_json)
    category_chart_data_json_str = json.dumps(category_chart_data)
    
    context = {
        'recent_expenses': recent_expenses,
        'monthly_total': monthly_total,
        'monthly_expenses_count': len(monthly_expenses),
        'category_spending': category_spending,
        'spending_trend_data_json': spending_trend_data_json_str,
        'category_chart_data_json': category_chart_data_json_str
    }
    return render(request, 'expenses/dashboard.html', context)


@login_required
def expense_list(request):
    """List all expenses for the logged-in user with filtering and pagination"""
    user_profile = get_user_profile(request.user)
    expenses = Expense.objects(user=user_profile)
    
    # Apply filters
    filter_form = ExpenseFilterForm(request.GET, user=user_profile)
    if filter_form.is_valid():
        # Date range filter
        start_date = filter_form.cleaned_data.get('start_date')
        end_date = filter_form.cleaned_data.get('end_date')
        if start_date:
            expenses = expenses.filter(date__gte=start_date)
        if end_date:
            expenses = expenses.filter(date__lte=end_date)
        
        # Category filter
        category = filter_form.cleaned_data.get('category')
        if category:
            expenses = expenses.filter(category=ObjectId(category))
        
        # Payment method filter
        payment_method = filter_form.cleaned_data.get('payment_method')
        if payment_method:
            expenses = expenses.filter(payment_method=payment_method)
        
        # Amount range filter
        min_amount = filter_form.cleaned_data.get('min_amount')
        max_amount = filter_form.cleaned_data.get('max_amount')
        if min_amount:
            expenses = expenses.filter(amount__gte=min_amount)
        if max_amount:
            expenses = expenses.filter(amount__lte=max_amount)
        
        # Search filter
        search = filter_form.cleaned_data.get('search')
        if search:
            expenses = expenses.filter(
                Q(description__icontains=search) |
                Q(notes__icontains=search) |
                Q(merchant_name__icontains=search)
            )
    
    expenses = expenses.order_by('-date')
    
    # Pagination
    paginator = Paginator(list(expenses), 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Calculate totals
    total_amount = sum(expense.amount for expense in expenses)
    
    context = {
        'expenses': page_obj,
        'filter_form': filter_form,
        'total_expenses': len(expenses),
        'total_amount': total_amount
    }
    return render(request, 'expenses/expense_list.html', context)


@login_required
def expense_detail(request, expense_id):
    """View expense details"""
    user_profile = get_user_profile(request.user)
    
    try:
        expense = Expense.objects.get(id=expense_id, user=user_profile)
        context = {'expense': expense}
        return render(request, 'expenses/expense_detail.html', context)
    except Expense.DoesNotExist:
        messages.error(request, 'Expense not found.')
        return redirect('expenses:expense_list')


@login_required
def manual_add_expense(request):
    """Add new expense with manual entry"""
    user_profile = get_user_profile(request.user)
    
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES, user=user_profile)
        if form.is_valid():
            try:
                expense = Expense(
                    user=user_profile,
                    description=form.cleaned_data['title'],
                    notes=form.cleaned_data['description'],
                    amount=form.cleaned_data['amount'],
                    category=ObjectId(form.cleaned_data['category']),
                    date=form.cleaned_data['date'],
                    payment_method=form.cleaned_data['payment_method']
                )
                
                if form.cleaned_data.get('location'):
                    from .models import ExpenseLocation
                    expense.location = ExpenseLocation(name=form.cleaned_data['location'])
                
                tags_list = form.cleaned_data.get('tags')
                if tags_list and isinstance(tags_list, list):
                    from .models import ExpenseTag
                    expense.tags = [ExpenseTag(name=tag.strip()) for tag in tags_list if tag.strip()]
                
                expense.is_recurring = form.cleaned_data.get('is_recurring', False)
                
                receipt_image = form.cleaned_data.get('receipt_image')
                if receipt_image:
                    expense.receipt_image.put(receipt_image, content_type=receipt_image.content_type)
                
                expense.save()
                update_budget_spending(expense, request)
                
                messages.success(request, 'Expense added successfully!')
                
                # Check if user wants to add another
                if request.POST.get('action') == 'save_and_add':
                    return redirect('expenses:manual_add_expense')
                return redirect('expenses:expense_detail', expense_id=str(expense.id))
                
            except Exception as e:
                messages.error(request, f'Error adding expense: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors in the form.')
    else:
        form = ExpenseForm(user=user_profile)
    
    context = {
        'form': form
    }
    
    return render(request, 'expenses/manual_add_expense.html', context)


@login_required
def ai_upload_expense(request):
    """Add new expense with AI receipt processing"""
    user_profile = get_user_profile(request.user)
    
    if request.method == 'POST':
        # AI Mode: Only validate receipt upload, no other fields required
        receipt_image = request.FILES.get('receipt_image')
        
        if not receipt_image:
            messages.error(request, 'Please upload a receipt image for AI processing.')
            return render(request, 'expenses/ai_upload_expense.html')
        
        try:
            # Get a default category for the user or create a temporary one
            default_category = ExpenseCategory.objects(user=user_profile, is_active=True).first()
            
            # If no category exists, create a temporary one
            if not default_category:
                default_category = ExpenseCategory(
                    user=user_profile,
                    name='Uncategorized',
                    description='Temporary category for AI processing',
                    color='#95A5A6',
                    icon='fas fa-question-circle'
                )
                default_category.save()
            
            # Create minimal expense with placeholder data
            # AI will fill in the actual details
            expense = Expense(
                user=user_profile,
                description='AI Processing...',  # Will be updated
                amount=Decimal('0.01'),  # Placeholder to satisfy validation - Will be updated by AI
                category=default_category,  # Required field
                date=datetime.utcnow().date(),
                payment_method='card',  # Default
                is_auto_categorized=False,
                ai_confidence_score=0.0,
                ai_suggestions=['Processing receipt with AI...']
            )
            
            # Save receipt image to GridFS
            expense.receipt_image.put(receipt_image, content_type=receipt_image.content_type)
            expense.save()
            
            # Trigger AI processing
            # process_receipt_with_ai(expense)
            
            messages.success(request, 'Receipt uploaded successfully! AI is analyzing your expense.')
            return redirect('expenses:expense_detail', expense_id=str(expense.id))
            
        except Exception as e:
            messages.error(request, f'Error processing receipt: {str(e)}')
            # Re-fetch the expense object if it was created but failed mid-process
            try:
                if 'expense' in locals() and expense.id:
                    expense.receipt_image.delete()
                    expense.delete()
            except Exception:
                pass
            return render(request, 'expenses/ai_upload_expense.html')
    
    else:
        # GET request - show AI upload form
        return render(request, 'expenses/ai_upload_expense.html')


@login_required
def edit_expense(request, expense_id):
    """Edit existing expense"""
    user_profile = get_user_profile(request.user)
    
    try:
        expense = Expense.objects.get(id=expense_id, user=user_profile)
        
        if request.method == 'POST':
            form = ExpenseForm(request.POST, request.FILES, user=user_profile)
            if form.is_valid():
                try:
                    # Store original values for budget calculation
                    original_amount = expense.amount
                    original_category = expense.category
                    original_date = expense.date
                    
                    # Update expense fields
                    expense.description = form.cleaned_data['title']  # Map title to description
                    expense.notes = form.cleaned_data['description']  # Map description to notes
                    expense.amount = form.cleaned_data['amount']
                    expense.category = ObjectId(form.cleaned_data['category'])
                    expense.date = form.cleaned_data['date']
                    expense.payment_method = form.cleaned_data['payment_method']
                    expense.is_recurring = form.cleaned_data.get('is_recurring', False)
                    expense.updated_at = datetime.utcnow()
                    
                    # Handle location
                    if form.cleaned_data.get('location'):
                        from .models import ExpenseLocation
                        expense.location = ExpenseLocation(name=form.cleaned_data['location'])
                    else:
                        expense.location = None
                    
                    # Handle tags safely
                    tags_list = form.cleaned_data.get('tags')
                    if tags_list and isinstance(tags_list, list):
                        from .models import ExpenseTag
                        expense.tags = [ExpenseTag(name=tag.strip()) for tag in tags_list if tag.strip()]
                    else:
                        expense.tags = []
                    
                    # Handle receipt image upload
                    receipt_image = form.cleaned_data.get('receipt_image')
                    if receipt_image:
                        # Delete old image if exists
                        if expense.receipt_image:
                            expense.receipt_image.delete()
                        expense.receipt_image.put(receipt_image, content_type=receipt_image.content_type)
                    
                    expense.save()
                    
                    # Update budget spending for both old and new categories/dates
                    try:
                        # Subtract original expense from original budget
                        if original_category and original_date:
                            original_budget = Budget.objects(
                                user=user_profile,
                                category=original_category,
                                month=original_date.month,
                                year=original_date.year
                            ).first()
                            
                            if original_budget:
                                original_budget.subtract_expense(original_amount)
                        
                        # Add updated expense to new budget
                        update_budget_spending(expense, request)
                    except Exception as e:
                        logger.error(f"Error updating budgets after expense edit: {str(e)}")
                    
                    messages.success(request, 'Expense updated successfully!')
                    return redirect('expenses:expense_detail', expense_id=getattr(expense, 'id', str(expense)))
                except Exception as e:
                    messages.error(request, f'Error updating expense: {str(e)}')
                    # Initialize form with submitted data to show errors
                    form = ExpenseForm(request.POST, request.FILES, user=user_profile)
            else:
                # Form is not valid, use the invalid form to show errors
                pass  # form is already assigned above
        else:
            # GET request - initialize form with existing data
            initial_data = {
                'title': expense.description or '',
                'amount': expense.amount,
                'description': expense.notes or '',
                'category': str(expense.category.id) if expense.category else '',
                'date': expense.date,
                'payment_method': expense.payment_method,
                'location': expense.location.name if expense.location else '',
                'tags': ', '.join([tag.name for tag in expense.tags]) if expense.tags else '',
                'is_recurring': expense.is_recurring
            }
            form = ExpenseForm(initial=initial_data, user=user_profile)
        
        context = {'expense': expense, 'form': form}
        return render(request, 'expenses/edit_expense.html', context)
    except Expense.DoesNotExist:
        messages.error(request, 'Expense not found.')
        return redirect('expenses:expense_list')


@login_required
@require_POST
def delete_expense(request, expense_id):
    """Delete expense"""
    user_profile = get_user_profile(request.user)
    
    try:
        expense = Expense.objects.get(id=expense_id, user=user_profile)
        
        # Store expense amount and category for budget update
        expense_amount = expense.amount
        expense_category = expense.category
        expense_date = expense.date
        
        # Delete receipt image if exists
        if expense.receipt_image:
            expense.receipt_image.delete()
        
        expense.delete()
        
        # Update budget spending (subtract the deleted expense)
        try:
            if expense_category and expense_date:
                budget = Budget.objects(
                    user=user_profile,
                    category=expense_category,
                    month=expense_date.month,
                    year=expense_date.year
                ).first()
                
                if budget:
                    budget.subtract_expense(expense_amount)
        except Exception as e:
            logger.error(f"Error updating budget after expense deletion: {str(e)}")
        
        messages.success(request, 'Expense deleted successfully!')
    except Expense.DoesNotExist:
        messages.error(request, 'Expense not found.')
    
    return redirect('expenses:expense_list')


@login_required
def category_list(request):
    """List all expense categories"""
    user_profile = get_user_profile(request.user)
    categories = ExpenseCategory.objects(user=user_profile).order_by('name')
    context = {'categories': categories}
    return render(request, 'expenses/category_list.html', context)


@login_required
def add_category(request):
    """Add new expense category"""
    user_profile = get_user_profile(request.user)
    
    if request.method == 'POST':
        form = ExpenseCategoryForm(request.POST)
        if form.is_valid():
            try:
                category = ExpenseCategory(
                    user=user_profile,
                    name=form.cleaned_data['name'],
                    description=form.cleaned_data['description'],
                    color=form.cleaned_data['color'],
                    icon=form.cleaned_data['icon'],
                    budget_limit=form.cleaned_data['budget_limit']
                )
                category.save()
                messages.success(request, 'Category added successfully!')
                return redirect('expenses:category_list')
            except Exception as e:
                messages.error(request, f'Error adding category: {str(e)}')
    else:
        form = ExpenseCategoryForm()
    
    context = {'form': form}
    return render(request, 'expenses/add_category.html', context)


@login_required
def budget_list(request):
    """List all budgets"""
    user_profile = get_user_profile(request.user)
    budgets = Budget.objects(user=user_profile).order_by('-year', '-month')
    context = {'budgets': budgets}
    return render(request, 'expenses/budget_list.html', context)


@login_required
def add_budget(request):
    """Add new budget"""
    user_profile = get_user_profile(request.user)
    
    if request.method == 'POST':
        form = BudgetForm(request.POST, user=user_profile)
        if form.is_valid():
            try:
                # Convert alert_threshold from float to percentage (0.8 = 80%)
                alert_threshold = form.cleaned_data['alert_threshold']
                if alert_threshold > 1.0:
                    alert_threshold = alert_threshold / 100
                
                # Get the category
                category = ExpenseCategory.objects.get(id=form.cleaned_data['category'])
                
                budget = Budget(
                    user=user_profile,
                    category=category,
                    monthly_limit=form.cleaned_data['monthly_limit'],
                    month=form.cleaned_data['month'],
                    year=form.cleaned_data['year'],
                    alert_threshold=alert_threshold
                )
                budget.save()
                messages.success(request, 'Budget created successfully!')
                return redirect('expenses:budget_list')
            except ExpenseCategory.DoesNotExist:
                messages.error(request, 'Selected category not found.')
            except Exception as e:
                messages.error(request, f'Error creating budget: {str(e)}')
    else:
        form = BudgetForm(user=user_profile)
    
    context = {'form': form}
    return render(request, 'expenses/add_budget.html', context)


@login_required
def get_notifications(request):
    """Get user notifications for AJAX requests"""
    user_profile = get_user_profile(request.user)
    
    try:
        # Get unread notifications
        notifications = Notification.objects(
            user=user_profile,
            is_read=False
        ).order_by('-created_at')[:10]
        
        notification_data = []
        for notification in notifications:
            notification_data.append({
                'id': str(notification.id),
                'title': notification.title,
                'message': notification.message,
                'type': notification.notification_type,
                'priority': notification.priority,
                'created_at': notification.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'action_url': notification.action_url or '#',
                'action_text': notification.action_text or 'View'
            })
        
        return JsonResponse({
            'notifications': notification_data,
            'count': len(notification_data)
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def expense_review(request, expense_id):
    user_profile = get_user_profile(request.user)
    
    try:
        expense = Expense.objects.get(id=expense_id, user=user_profile)
        
        if request.method == 'POST':
            # User confirmed the AI-extracted details
            action = request.POST.get('action')
            
            if action == 'confirm':
                # Mark as verified and redirect to detail
                expense.is_verified = True
                expense.save()
                messages.success(request, 'Expense confirmed and saved!')
                return redirect('expenses:expense_detail', expense_id=getattr(expense, 'id', str(expense)))
            elif action == 'edit':
                # Redirect to edit form
                return redirect('expenses:edit_expense', expense_id=getattr(expense, 'id', str(expense))) # Corrected redirect name
        
        # For now, simulate AI-extracted data (This part of your code is still using a placeholder simulation)
        ai_suggestions = {
            'suggested_category': expense.category.name if expense.category else 'Uncategorized',
            'suggested_merchant': expense.merchant_name or 'Unknown Merchant',
            'suggested_amount': float(expense.amount) if expense.amount else 0.0,
            'confidence_score': int(expense.ai_confidence_score * 100) if expense.ai_confidence_score else 0,
            'extracted_text': expense.receipt_text or 'AI text extraction pending/failed'
        }
        
        context = {
            'expense': expense,
            'ai_suggestions': ai_suggestions,
            'itemized_expenses': expense.itemized_expenses
        }
        return render(request, 'expenses/expense_review.html', context)
        
    except Expense.DoesNotExist:
        messages.error(request, 'Expense not found.')
        return redirect('expenses:expense_list')


@login_required
def split_expense(request, expense_id):
    """Simple view to split an expense between participants"""
    user_profile = get_user_profile(request.user)
    
    try:
        expense = Expense.objects.get(id=expense_id, user=user_profile)
        
        if request.method == 'POST':
            # Get split data from form
            participants = request.POST.getlist('participants')
            amounts = request.POST.getlist('amounts')
            
            # Validate that we have participants and amounts
            if not participants or not amounts:
                messages.error(request, 'Please add at least one participant.')
                return render(request, 'expenses/split_expense.html', {'expense': expense})
            
            # Create split record in the splitting app
            from apps.splitting.models import SplitExpense, SplitParticipant
            from decimal import Decimal
            
            # Calculate total split amount
            total_split = sum(Decimal(amount) for amount in amounts)
            
            # Check if total matches expense amount
            if total_split != expense.amount:
                messages.error(request, f'Total split amount (₹{total_split}) must equal expense amount (₹{expense.amount}).')
                return render(request, 'expenses/split_expense.html', {'expense': expense})
            
            # Create split expense record
            split_expense = SplitExpense(
                expense=expense,
                total_amount=expense.amount,
                created_by=user_profile,
                split_type='custom',
                title=f"Split: {expense.description}",
                description=f"Split of ₹{expense.amount} for {expense.description}"
            )
            
            # Add participants
            for i, participant in enumerate(participants):
                if participant and Decimal(amounts[i]) > 0:
                    split_participant = SplitParticipant(
                        name=participant,
                        amount_owed=Decimal(amounts[i])
                    )
                    split_expense.participants.append(split_participant)
            
            # Save the split expense
            split_expense.save()
            
            # Mark original expense as split
            expense.is_split = True
            expense.split_count = len(split_expense.participants)
            expense.save()
            
            messages.success(request, 'Expense split successfully!')
            return redirect('expenses:expense_detail', expense_id=expense_id)
        else:
            # GET request - show split form
            context = {
                'expense': expense,
                'participants': []  # For now, we'll add participants manually
            }
            return render(request, 'expenses/split_expense.html', context)
            
    except Expense.DoesNotExist:
        messages.error(request, 'Expense not found.')
        return redirect('expenses:expense_list')