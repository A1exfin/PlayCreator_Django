from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views.generic import CreateView, DetailView, ListView
from .models import NewsPost
from .forms import NewsCreationForm


class NewsPostsListView(ListView):
    model = NewsPost
    template_name = 'news/news_list.html'
    context_object_name = 'news'
    extra_context = {'title': 'Новости'}


class NewsPostView(DetailView):
    model = NewsPost
    template_name = 'news/news_post.html'
    context_object_name = 'news_post'
    extra_context = {'title': 'Новости'}


class NewsPostCreateView(LoginRequiredMixin, CreateView):  ############### Написать миксин проверки прав
    form_class = NewsCreationForm
    template_name = 'news/add_news_post.html'
    extra_context = {'title': 'Публикация новости'}


