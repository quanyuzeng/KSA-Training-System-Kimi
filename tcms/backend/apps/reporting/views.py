from django.shortcuts import render

# 简单的占位视图
def report_list(request):
    return render(request, 'api/docs.html')

def report_detail(request, pk):
    return render(request, 'api/docs.html')

def template_list(request):
    return render(request, 'api/docs.html')

def auditlog_list(request):
    return render(request, 'api/docs.html')