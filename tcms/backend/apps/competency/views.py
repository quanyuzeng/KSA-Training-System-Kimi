from django.shortcuts import render

# 简单的占位视图
def competency_list(request):
    return render(request, 'api/docs.html')

def competency_detail(request, pk):
    return render(request, 'api/docs.html')

def assessment_list(request):
    return render(request, 'api/docs.html')

def certificate_list(request):
    return render(request, 'api/docs.html')

def certificate_detail(request, pk):
    return render(request, 'api/docs.html')