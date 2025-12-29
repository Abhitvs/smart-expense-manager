"""
Views for splitting app.
"""

from django.shortcuts import render, redirect
from django.views.generic import TemplateView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from decimal import Decimal
from datetime import datetime
from apps.splitting.models import SplitExpense, SplitParticipant
from apps.accounts.models import UserProfile


@method_decorator(login_required, name='dispatch')
class SplitListView(TemplateView):
    template_name = 'splitting/split_list.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Fetch actual split records from the database
        try:
            # Get the current user profile
            user_profile = UserProfile.objects(username=self.request.user.username).first()
            
            if user_profile:
                # Fetch split expenses created by this user
                split_expenses = SplitExpense.objects(created_by=user_profile)
                
                # Convert to template-friendly format
                active_splits = []
                completed_splits = []
                
                for split in split_expenses:
                    split_data = {
                        'id': str(split.id),
                        'description': split.title or split.description,
                        'date': split.created_at.strftime('%Y-%m-%d') if split.created_at else '',
                        'total_amount': split.total_amount,
                        'status': 'completed' if split.is_settled else 'pending',
                        'participants': []
                    }
                    
                    # Process participants
                    for participant in split.participants:
                        participant_data = {
                            'name': participant.get_display_name(),
                            'amount': participant.amount_owed,
                            'paid': participant.is_settled
                        }
                        split_data['participants'].append(participant_data)
                    
                    # Categorize splits
                    if split.is_settled:
                        completed_splits.append(split_data)
                    else:
                        active_splits.append(split_data)
                
                context['active_splits'] = active_splits
                context['completed_splits'] = completed_splits
            else:
                context['active_splits'] = []
                context['completed_splits'] = []
                
        except Exception as e:
            # Fallback to sample data if there's an error
            print(f"Error fetching splits: {e}")
            context['active_splits'] = []
            context['completed_splits'] = []
        
        return context


@method_decorator(login_required, name='dispatch')
class SplitCreateView(TemplateView):
    template_name = 'splitting/split_form.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get expense_id from query parameters if available
        expense_id = self.request.GET.get('expense_id')
        
        # If we have an expense_id, we could pre-populate the form
        if expense_id:
            # In a real implementation, we would fetch the expense details
            # For now, we'll just pass the ID to the template
            context['expense_id'] = expense_id
            
        return context
    
    def post(self, request, *args, **kwargs):
        # Handle form submission
        description = request.POST.get('description')
        total_amount = request.POST.get('total_amount')
        split_type = request.POST.get('split_type')
        
        # Get participant data
        participant_names = request.POST.getlist('participant_name[]')
        participant_amounts = request.POST.getlist('participant_amount[]')
        
        print(f"DEBUG: Received form data - description: {description}, total_amount: {total_amount}, split_type: {split_type}")
        print(f"DEBUG: Participant names: {participant_names}")
        print(f"DEBUG: Participant amounts: {participant_amounts}")
        
        try:
            # Get the current user profile
            user_profile = UserProfile.objects(username=request.user.username).first()
            
            if not user_profile:
                raise Exception("User profile not found")
            
            print(f"DEBUG: Found user profile: {user_profile.username}")
            
            # Create a dummy expense for standalone splits
            from apps.expenses.models import Expense, ExpenseCategory
            
            # Get or create a default category for splits
            category = ExpenseCategory.objects(name='Splits').first()
            if not category:
                category = ExpenseCategory(
                    name='Splits',
                    slug='splits',
                    description='Split expenses',
                    is_system=True
                )
                category.save()
            
            # Create a dummy expense
            dummy_expense = Expense(
                user=user_profile,
                amount=Decimal(total_amount or '0'),
                description=description or 'Split Expense',
                category=category,
                date=datetime.utcnow()
            )
            dummy_expense.save()
            
            # Create a new split expense
            split_expense = SplitExpense(
                expense=dummy_expense,
                title=description or 'Split Expense',
                description=description or 'Split Expense',
                total_amount=Decimal(total_amount or '0'),
                created_by=user_profile,
                split_type=split_type or 'equal'
            )
            
            print(f"DEBUG: Created split expense object")
            
            # Add participants
            for i, name in enumerate(participant_names):
                if name and i < len(participant_amounts):
                    participant_data = {
                        'name': name,
                        'amount_owed': Decimal(participant_amounts[i] or '0')
                    }
                    split_expense.add_participant(participant_data)
                    print(f"DEBUG: Added participant {name} with amount {participant_amounts[i]}")
            
            # Save the split expense
            split_expense.save()
            print(f"DEBUG: Saved split expense with ID: {getattr(split_expense, 'id', 'No ID')}")
            
            messages.success(request, f'Split "{description}" for ₹{total_amount} created successfully!')
        except Exception as e:
            print(f"DEBUG: Error creating split: {str(e)}")
            messages.error(request, f'Error creating split: {str(e)}')
        
        # Redirect to the list page
        return HttpResponseRedirect('/splitting/')


@method_decorator(login_required, name='dispatch')
class SplitDetailView(TemplateView):
    template_name = 'splitting/split_detail.html'


@method_decorator(login_required, name='dispatch')
class SplitEditView(TemplateView):
    template_name = 'splitting/split_form.html'


@method_decorator(login_required, name='dispatch')
class SplitDeleteView(TemplateView):
    template_name = 'splitting/split_delete.html'


@method_decorator(login_required, name='dispatch')
class SplitRequestView(TemplateView):
    template_name = 'splitting/split_request.html'


@method_decorator(login_required, name='dispatch')
class AcceptSplitView(TemplateView):
    template_name = 'splitting/accept_split.html'


@method_decorator(login_required, name='dispatch')
class DeclineSplitView(TemplateView):
    template_name = 'splitting/decline_split.html'


@method_decorator(login_required, name='dispatch')
class RecordPaymentView(TemplateView):
    template_name = 'splitting/record_payment.html'
    
    def post(self, request, *args, **kwargs):
        # Handle payment recording
        participant_name = request.POST.get('participant_name')
        split_id = request.POST.get('split_id')
        
        # In a real implementation, we would update the database
        # For now, just return a success response
        messages.success(request, f'{participant_name} marked as paid successfully!')
        return JsonResponse({'status': 'success', 'message': f'{participant_name} marked as paid successfully!'})


@method_decorator(login_required, name='dispatch')
class SettlementListView(TemplateView):
    template_name = 'splitting/settlement_list.html'


@method_decorator(login_required, name='dispatch')
class SettlementCreateView(TemplateView):
    template_name = 'splitting/settlement_form.html'


@method_decorator(login_required, name='dispatch')
class GroupListView(TemplateView):
    template_name = 'splitting/group_list.html'


@method_decorator(login_required, name='dispatch')
class GroupCreateView(TemplateView):
    template_name = 'splitting/group_form.html'


@method_decorator(login_required, name='dispatch')
class GroupDetailView(TemplateView):
    template_name = 'splitting/group_detail.html'


@method_decorator(login_required, name='dispatch')
class JoinGroupView(TemplateView):
    template_name = 'splitting/join_group.html'


@method_decorator(login_required, name='dispatch')
class JoinGroupByCodeView(TemplateView):
    template_name = 'splitting/join_group.html'