from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, SetPasswordForm
from django import forms
from .models import Order, Product, Category

class ChangePasswordForm(SetPasswordForm):
    class Meta:
        model = User
        fields = ['new_password1', 'new_password2']

    def __init__(self, *args, **kwargs):
        super(ChangePasswordForm, self).__init__(*args, **kwargs)

        self.fields['new_password1'].widget.attrs['class'] = 'form-control'
        self.fields['new_password1'].widget.attrs['placeholder'] = 'Mật khẩu mới'
        self.fields['new_password1'].label = ''
        self.fields['new_password1'].help_text = '''
            <ul class="form-text text-muted small">
                <li>Mật khẩu không được quá giống với thông tin cá nhân khác.</li>
                <li>Mật khẩu phải chứa ít nhất 8 ký tự.</li>
                <li>Mật khẩu không được là mật khẩu phổ biến thường dùng.</li>
                <li>Mật khẩu không được chỉ chứa toàn chữ số.</li>
            </ul>
        '''

        self.fields['new_password2'].widget.attrs['class'] = 'form-control'
        self.fields['new_password2'].widget.attrs['placeholder'] = 'Xác nhận mật khẩu'
        self.fields['new_password2'].label = ''
        self.fields['new_password2'].help_text = '<span class="form-text text-muted"><small>Nhập lại mật khẩu giống hệt phía trên để xác nhận.</small></span>'


class UpdateUserForm(UserChangeForm):
	password = None
	email = forms.EmailField(label="", widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Địa chỉ email'}))
	first_name = forms.CharField(label="", max_length=100, widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Tên'}))
	last_name = forms.CharField(label="", max_length=100, widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Họ'}))

	class Meta:
		model = User
		fields = ('username', 'first_name', 'last_name', 'email')

	def __init__(self, *args, **kwargs):
		super(UpdateUserForm, self).__init__(*args, **kwargs)

		self.fields['username'].widget.attrs['class'] = 'form-control'
		self.fields['username'].widget.attrs['placeholder'] = 'Tên đăng nhập'
		self.fields['username'].label = ''
		self.fields['username'].help_text = '<span class="form-text text-muted"><small>Bắt buộc. Tối đa 150 ký tự. Chỉ bao gồm chữ cái, chữ số và các ký tự @/./+/-/_.</small></span>'

    
    
    
class SignUpForm(UserCreationForm):
	email = forms.EmailField(label="", widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Địa chỉ email'}))
	first_name = forms.CharField(label="", max_length=100, widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Tên'}))
	last_name = forms.CharField(label="", max_length=100, widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Họ'}))

	class Meta:
		model = User
		fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

	def __init__(self, *args, **kwargs):
		super(SignUpForm, self).__init__(*args, **kwargs)

		self.fields['username'].widget.attrs['class'] = 'form-control'
		self.fields['username'].widget.attrs['placeholder'] = 'Tên đăng nhập'
		self.fields['username'].label = ''
		self.fields['username'].help_text = '<span class="form-text text-muted"><small>Bắt buộc. Tối đa 150 ký tự. Chỉ bao gồm chữ cái, chữ số và các ký tự @/./+/-/_.</small></span>'

		self.fields['password1'].widget.attrs['class'] = 'form-control'
		self.fields['password1'].widget.attrs['placeholder'] = 'Mật khẩu'
		self.fields['password1'].label = ''
		self.fields['password1'].help_text = '''
            <ul class="form-text text-muted small">
                <li>Mật khẩu không được quá giống với thông tin cá nhân khác.</li>
                <li>Mật khẩu phải chứa ít nhất 8 ký tự.</li>
                <li>Mật khẩu không được là mật khẩu phổ biến thường dùng.</li>
                <li>Mật khẩu không được chỉ chứa toàn chữ số.</li>
            </ul>
        '''

		self.fields['password2'].widget.attrs['class'] = 'form-control'
		self.fields['password2'].widget.attrs['placeholder'] = 'Xác nhận mật khẩu'
		self.fields['password2'].label = ''
		self.fields['password2'].help_text = '<span class="form-text text-muted"><small>Vui lòng nhập lại mật khẩu y hệt như trên để xác thực.</small></span>'
  
  
  
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'email', 'address', 'city', 'state', 'zipcode', 'shipped']
        
        # Định nghĩa widget cho từng trường một cách thủ công nhưng an toàn
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập họ tên...'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Nhập email...'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập địa chỉ...'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập thành phố...'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập tỉnh/thành...'}),
            'zipcode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập mã bưu điện...'}),
            'shipped': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'description', 'image', 
            'screen', 'os', 'camera_back', 'camera_front', 
            'cpu', 'battery', 'youtube_id'
        ]
        
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tên sản phẩm...'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'screen': forms.TextInput(attrs={'class': 'form-control'}),
            'os': forms.TextInput(attrs={'class': 'form-control'}),
            'camera_back': forms.TextInput(attrs={'class': 'form-control'}),
            'camera_front': forms.TextInput(attrs={'class': 'form-control'}),
            'cpu': forms.TextInput(attrs={'class': 'form-control'}),
            'battery': forms.TextInput(attrs={'class': 'form-control'}),
            'youtube_id': forms.TextInput(attrs={'class': 'form-control border-danger', 'placeholder': 'Dán ID hoặc nguyên link YouTube vào đây...'}),
        }
        labels = {
            'name': 'Tên điện thoại',
            'category': 'Danh mục',
            'image': 'Hình ảnh sản phẩm',
            'youtube_id': 'Link Video YouTube (Tùy chọn)',
        }
        

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tên danh mục mới...'}),
        }