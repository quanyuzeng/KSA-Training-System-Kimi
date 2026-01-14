from django.shortcuts import render

def questionbank_list(request):
    return render(request, 'api/docs.html')

def question_list(request):
    return render(request, 'api/docs.html')

def exam_list(request):
    return render(request, 'api/docs.html')

def exam_detail(request, pk):
    return render(request, 'api/docs.html')

def examresult_list(request):
    return render(request, 'api/docs.html')