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