from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ImageCreateForm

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

# Create your views here.
