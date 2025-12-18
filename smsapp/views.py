from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Student
from .forms import StudentForm
import openpyxl
from django.http import HttpResponse
from reportlab.pdfgen import canvas


@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

@login_required
def add_student(request):
    form = StudentForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('student_list')
    return render(request, 'add_student.html', {'form': form})

@login_required
def student_list(request):
    query = request.GET.get('q')
    students = Student.objects.all()
    if query:
        students = students.filter(name__icontains=query)
    return render(request, 'student_list.html', {'students': students})

@login_required
def edit_student(request, id):
    student = Student.objects.get(id=id)
    form = StudentForm(request.POST or None, instance=student)
    if form.is_valid():
        form.save()
        return redirect('student_list')
    return render(request, 'edit_student.html', {'form': form})


@login_required
def delete_student(request, id):
    student = Student.objects.get(id=id)
    student.delete()
    return redirect('student_list')

@login_required
def export_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(['Name','Email','Mobile','Course'])
    for s in Student.objects.all():
        ws.append([s.name, s.email, s.mobile, s.course])
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=students.xlsx'
    wb.save(response)
    return response

@login_required
def export_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename=students.pdf'
    p = canvas.Canvas(response)
    y = 800
    for s in Student.objects.all():
        p.drawString(50, y, f"{s.name} | {s.email} | {s.course}")
        y -= 20
    p.showPage()
    p.save()
    return response