import json
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.shortcuts import render
from .utils import create_jwt_response, get_user_from_jwt

User = get_user_model()


def signup_page(request):
    """Render signup page"""
    return render(request, 'accounts/signup.html')


def signin_page(request):
    """Render signin page"""
    return render(request, 'accounts/signin.html')


@csrf_exempt
@require_http_methods(["POST"])
def signup_api(request):
    """Handle user registration"""
    try:
        data = json.loads(request.body)

        # Extract data
        email = data.get('email', '').strip().lower()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()

        # Basic validation
        if not email or not username or not password:
            return JsonResponse({
                'success': False,
                'message': 'Email, username, and password are required'
            }, status=400)

        # Check if user already exists
        if User.objects.filter(email=email).exists():
            return JsonResponse({
                'success': False,
                'message': 'User with this email already exists'
            }, status=400)

        if User.objects.filter(username=username).exists():
            return JsonResponse({
                'success': False,
                'message': 'Username already taken'
            }, status=400)

        # Create user
        user = User.objects.create_user(
            email=email,
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Return JWT cookie response
        return create_jwt_response(user, "Account created successfully!")

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'An error occurred during registration'
        }, status=500)


# @csrf_exempt
@require_http_methods(["POST"])
def signin_api(request):
    """Handle user login"""
    try:
        data = json.loads(request.body)

        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return JsonResponse({
                'success': False,
                'message': 'Email and password are required'
            }, status=400)

        # Authenticate user
        user = authenticate(request, username=email, password=password)

        if user is None:
            return JsonResponse({
                'success': False,
                'message': 'Invalid email or password'
            }, status=401)

        if not user.is_active:
            return JsonResponse({
                'success': False,
                'message': 'Account is disabled'
            }, status=401)

        # Return JWT cookie response
        return create_jwt_response(user, "Logged in successfully!")

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'An error occurred during login'
        }, status=500)


@require_http_methods(["POST"])
def signout_api(request):
    """Handle user logout"""
    response = JsonResponse({
        'success': True,
        'message': 'Logged out successfully'
    })

    # Clear the auth cookie
    response.delete_cookie('auth_token')
    return response


def profile_page(request):
    """Render user profile/dashboard page"""
    return render(request, 'accounts/profile.html')


@require_http_methods(["GET"])
def profile_api(request):
    """Get current user profile (protected route example)"""
    user = get_user_from_jwt(request)

    if not user:
        return JsonResponse({
            'success': False,
            'message': 'Authentication required'
        }, status=401)

    return JsonResponse({
        'success': True,
        'user': {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'full_name': user.get_full_name(),
            'age': user.age,
            'bio': user.bio,
            'is_email_verified': user.is_email_verified,
            'date_joined': user.date_joined.isoformat()
        }
    })


@require_http_methods(["GET"])
def auth_status_api(request):
    """Check if user is authenticated and return user data"""
    user = get_user_from_jwt(request)

    if not user:
        return JsonResponse({
            'authenticated': False,
            'user': None
        })

    return JsonResponse({
        'authenticated': True,
        'user': {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'full_name': user.get_full_name(),
            'age': user.age,
            'bio': user.bio,
            'is_email_verified': user.is_email_verified,
            'date_joined': user.date_joined.isoformat()
        }
    })
