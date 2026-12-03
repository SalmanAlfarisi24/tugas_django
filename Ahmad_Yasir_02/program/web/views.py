from django.shortcuts import render


def home_view(request):
    return render(request, "themes/main.html", {
        'is_home': True,
    })


def kontak_view(request):
    return render(request, 'themes/kontak.html', {
    })
