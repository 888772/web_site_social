from django.contrib import messages
from django.contrib.auth import  get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.shortcuts import get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from .forms import ImageCreateForm
from .models import Image
from actions.utils import create_action

User = get_user_model()

@login_required
def image_create(request):
    if request.method == 'POST':
        #formulario é enviado
        form = ImageCreateForm(data=request.POST)
        if form.is_valid():
            # verificando se o formulario é valido
            cd = form.cleaned_data
            new_image = form.save(commit=False)
            # relacionando o usuario ao item (imagem)
            new_image.user = request.user
            new_image.save()
            create_action(request.user, 'bookmarked image', new_image)
            messages.success(request, "IMAGE ADDED SUCCESSFULLY")
            #REDIRECIONANDO AOS DETALHES DO NOVO ITEM CRIADO
            return redirect(new_image.get_absolute_url())
    else:
        # criando o formulario com dados vindos do bookmarklet via GET
        form = ImageCreateForm(data=request.GET)
    return render(
        request,
        'images/image/create.html',
        {'section': 'images', 'form': form}
    )

def image_detail(request, id, slug):
    image = get_object_or_404(Image, id=id, slug=slug)
    return render(
        request,
        'images/image/detail.html',
        {'section': 'images', 'image': image}
    )
@login_required
@require_POST
def image_like(request):
    image_id = request.POST.get('id')
    action = request.POST.get('action')
    if image_id and action:
        try:
            image = Image.objects.get(id=image_id)
            if action == 'like':
                image.users_like.add(request.user)
                create_action(request.user, 'likes', image)
            else:
                image.users_like.remove(request.user)
        except Image.DoesNotExist:
            return JsonResponse(
                {'status': 'error', 'message': 'A imagem não existe.'},
                status=404
            )
    return JsonResponse({'status': 'error'})

@login_required
def image_list(request):
    images = Image.objects.all()
    paginator = Paginator(images, 8)
    page = request.GET.get('page')
    images_only = request.GET.get('images_only')
    try:
        images = paginator.page(page)
    except PageNotAnInteger:
        # se a pagina não for um inteiro, retorna a primeira pagina
        images = paginator.page(1)
    except EmptyPage:
        if images_only:
            # se a requisição for ajax e a pagina estiver vazia, retorna uma resposta vazia
            return HttpResponse('')
        # se a pagina estiver fora do intervalo, retorna a ultima pagina de resultados
        images = paginator.page(paginator.num_pages)
    if images_only:
        return render(
            request,
            'images/image/list_images.html',
            {'section': 'images', 'images': images}
        )
    return render(
        request,
        'images/image/list.html',
        {'section': 'images', 'images': images}
    )
# Create your views here.
