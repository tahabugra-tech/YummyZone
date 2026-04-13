from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        address = request.POST.get("address")

        if User.objects.filter(username=username).exists():
            return render(request, "order/accounts.html", {
                "error": "Bu kullanıcı adı zaten alınmış."
            })

        user = User.objects.create_user(username=username, password=password)

        profile = user.userprofile
        profile.address = address
        profile.save()

        login(request, user)
        return redirect("dashboard")

    return render(request, "order/accounts.html")

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("dashboard")

        return render(request, "order/accounts.html", {
            "error": "Kullanıcı adı veya şifre hatalı."
        })

    return render(request, "order/accounts.html")



def logout_view(request):
    logout(request)
    return redirect("dashboard")

@login_required
def update_address(request):
    if request.method == "POST":
        new_address = request.POST.get("address")
        profile = request.user.userprofile
        profile.address = new_address
        profile.save()

    return redirect("dashboard")