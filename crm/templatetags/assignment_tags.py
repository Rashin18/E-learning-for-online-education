from django import template

register = template.Library()

@register.filter
def filter_student(submissions, student):
    return submissions.filter(student=student)
