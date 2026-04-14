from django.core.paginator import Paginator
from django.urls import reverse_lazy
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Post,Comment,Category,PostCategory,Author
from .filters import PostFilter
from .forms import PostForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages

class PostListView(ListView):
    model = Post
    context_object_name = 'posts'
    ordering = '-date_posted'
    template_name = 'post_list.html'
    paginate_by = 2

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = PostFilter(self.request.GET, queryset=queryset)
        return self.filterset.qs
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filterset
        return context


class PostArticle(DetailView):
    model = Post
    context_object_name = 'post'
    template_name = 'post_detail.html'

def news_search(request):
    posts = Post.objects.all()
    filterset = PostFilter(request.GET, queryset=posts)
    filtered_posts = filterset.qs

    paginator = Paginator(filtered_posts, 2)
    page_number = request.GET.get('page',1)
    page_obj = paginator.get_page(page_number)

    return render(request,'news_search.html',{
        'posts':page_obj,
        'filterset':filterset,
        'page_obj':page_obj,
    })


class BasePostCreateView(CreateView):
    model = Post
    form_class = PostForm
    template_name = 'post_edit.html'
    permission_required = 'NewPortal.add_post'
    raise_exception = False

    def handle_no_permission(self):
        messages.error(self.request, 'У вас нет прав на создание публикаций. Станьте автором!')
        return redirect('/news/')



    def form_valid(self, form):
        post = form.save(commit=False)
        post.author = Author.objects.get(user=self.request.user)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('post_detail', kwargs={'pk': self.object.pk})


class NewsCreateView(BasePostCreateView):
    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'news'  # тип = новость
        return super().form_valid(form)


class ArticleCreateView(BasePostCreateView):
    def form_valid(self, form):
        post = form.save(commit=False)
        post.post_type = 'article'  # тип = статья
        return super().form_valid(form)



class PostUpdateView(UpdateView,LoginRequiredMixin):
    model = Post
    form_class = PostForm
    template_name = 'post_edit.html'
    permission_required = 'NewPortal.change_post'
    raise_exception = False

    def handle_no_permission(self):
        messages.error(self.request, 'У вас нет прав на редактирование публикаций')
        return redirect('/news/')

    def get_success_url(self):
        return reverse_lazy('post_detail', kwargs={'pk': self.object.pk})



class PostDeleteView(DeleteView):
    model = Post
    template_name = 'post_confirm_delete.html'
    success_url = reverse_lazy('news_list')  # после удаления вернуться к списку
    permission_required = 'NewPortal.delete_post'  # Право на удаление поста
    raise_exception = False

    def handle_no_permission(self):
        messages.error(self.request, 'У вас нет прав на удаление публикаций.')
        return redirect('/news/')


@login_required
def become_author(request):
    user = request.user


    if user.groups.filter(name='authors').exists():
        messages.warning(request, 'Вы уже являетесь автором!')
    else:
        authors_group, created = Group.objects.get_or_create(name='authors')
        user.groups.add(authors_group)
        messages.success(request, 'Поздравляем! Теперь вы автор и можете создавать новости и статьи.')

    return redirect(request.META.get('HTTP_REFERER', '/news/'))