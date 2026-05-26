import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib.auth.decorators import login_required
from .models import MenuItem, Review


@csrf_exempt
@require_POST
@login_required
def submit_review(request, item_id):
    """Submit or update a star rating + comment for a menu item."""
    try:
        data = json.loads(request.body)
        rating = int(data.get('rating', 0))
        comment = data.get('comment', '').strip()

        if not (1 <= rating <= 5):
            return JsonResponse({'error': 'Rating must be between 1 and 5'}, status=400)

        item = MenuItem.objects.get(id=item_id)

        review, created = Review.objects.update_or_create(
            item=item,
            user=request.user,
            defaults={'rating': rating, 'comment': comment},
        )

        return JsonResponse({
            'success': True,
            'created': created,
            'avg_rating': item.avg_rating(),
            'review_count': item.review_count(),
            'message': 'Review submitted!' if created else 'Review updated!',
        })

    except MenuItem.DoesNotExist:
        return JsonResponse({'error': 'Item not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(['GET'])
def get_reviews(request, item_id):
    """Return all reviews for a menu item."""
    try:
        item = MenuItem.objects.get(id=item_id)
        reviews = item.reviews.select_related('user').all()

        # Find current user's review if logged in
        user_review = None
        if request.user.is_authenticated:
            ur = reviews.filter(user=request.user).first()
            if ur:
                user_review = {'rating': ur.rating, 'comment': ur.comment}

        return JsonResponse({
            'success': True,
            'item_name': item.name,
            'avg_rating': item.avg_rating(),
            'review_count': item.review_count(),
            'user_review': user_review,
            'reviews': [
                {
                    'username': r.user.get_full_name() or r.user.username,
                    'rating': r.rating,
                    'comment': r.comment,
                    'date': r.created_at.strftime('%b %d, %Y'),
                }
                for r in reviews
            ],
        })

    except MenuItem.DoesNotExist:
        return JsonResponse({'error': 'Item not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
