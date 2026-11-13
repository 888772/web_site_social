from django.shortcuts import get_object_or_404, render
from django.contrib.auth import authenticate, get_user_model ,login
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Profile
from .forms import (
    LoginForm,
    UserRegistrationForm,
    UserEditForm,
    ProfileEditForm
    )

User = get_user_model()

# METODO DE LOGIN
def user_login(request):
    # VERIFICANDO SE O METODO DE REQUISIÇÃO É POST
    if request.method == 'POST':
        # INSTANCIANDO O FORMULARIO COM OS DADOS ENVIADOS
        form = LoginForm(request.POST)
        # VERIFICANDO SE O FORMULARIO É VALIDO
        if form.is_valid():
            # PEGANDO OS DADOS LIMPOS DO FORMULARIO
            cd = form.cleaned_data
            # AUTENTICANDO O USUARIO
            user = authenticate(
                request,
                username=cd['username'],
                password=cd['password']
            )
            # VERIFICANDO SE O USUARIO FOI AUTENTICADO
            if user is not None:
                # VERIFICANDO SE O USUARIO ESTÁ ATIVO
                if user.is_active:
                    # LOGANDO O USUARIO
                    login(request, user)
                    return HttpResponse('Authenticated successfully')
                # SE NÃO ESTIVER ATIVO, O USUARIO ESTÁ DESATIVADO
                else:
                    return HttpResponse('Disabled account')
                # SE NÃO FOR AUTENTICADO, O USUARIO NÃO ESTÁ REGISTRADO
            else:
                return HttpResponse('Invalid login')
    else:
        form = LoginForm()
    return render(
        request,
        'account/login.html',
        {'form': form}
    )

@login_required
def dashboard(request):
    return render(
        request,
        'account/dashboard.html',
        {'section': 'dashboard'}
    )

def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            # Create a new user object but avoid saving it yet
            new_user = user_form.save(commit=False)
            # Set the chosen password
            new_user.set_password(user_form.cleaned_data['password'])
            # Save the User object
            new_user.save()
            # Criar um perfil de usuario
            Profile.objects.create(user=new_user)
            return render(
                request,
                'account/register_done.html',
                {'new_user': new_user}
            )
    else:
        user_form = UserRegistrationForm()
    return render(
        request,
        'account/register.html',
        {'user_form': user_form}
    )

@login_required
def edit(request):
    if request.method == 'POST':
        user_form = UserEditForm(
            instance=request.user,
            data=request.POST
        )
        profile_form = ProfileEditForm(
            instance=request.user.profile,
            data=request.POST,
            files=request.FILES
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(
                request,
                'Profile Updated Sucessfully'
            )
        else:
            messages.error(request, "Error Updating your profile")
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = ProfileEditForm(instance=request.user.profile)
    return render(
        request,
        'account/edit.html',
        {
            'user_form': user_form,
            'profile_form': profile_form
        }
    )

@login_required
def user_list(request):
    users = User.objects.filter(is_active=True)
    return render(
        request,
        'account/user/list.html',
        {'section': 'people', 'users': users}
    )

@login_required
def user_detail(request, username):
    user = get_object_or_404(User, username=username, is_active=True)
    return render(
        request,
        'account/user/detail.html',
        {'section': 'people', 'user': user}
    )
# Create your views here.
