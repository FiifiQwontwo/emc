from django import forms
from .models import SparePart, SparePartImage, SparePartReview


class SparePartForm(forms.ModelForm):
    class Meta:
        model = SparePart
        exclude = ('dealer', 'slug', 'created_at', 'updated_at')

        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'part_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter part name'
            }),
            'brand': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Brand (optional)'
            }),
            'part_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Part number (optional)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Description'
            }),
            'compatible_vehicles': forms.SelectMultiple(attrs={
                'class': 'form-control'
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'stock_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),
            'is_genuine': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'main_image': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'video': forms.FileInput(attrs={
                'class': 'form-control'
            }),
        }

    def clean_unit_price(self):
        price = self.cleaned_data.get('unit_price')
        if price <= 0:
            raise forms.ValidationError("Price must be greater than 0.")
        return price


class SparePartImageForm(forms.ModelForm):
    class Meta:
        model = SparePartImage
        fields = ['image']

        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            })
        }


# class SparePartOrderForm(forms.ModelForm):
#
#     class Meta:
#         model = SparePartOrder
#         exclude = ('customer', 'unit_cost', 'total_cost', 'status', 'order_date')
#
#         widgets = {
#             'spare_part': forms.Select(attrs={
#                 'class': 'form-control'
#             }),
#             'quantity': forms.NumberInput(attrs={
#                 'class': 'form-control',
#                 'min': 1
#             }),
#             'delivery_address': forms.Textarea(attrs={
#                 'class': 'form-control',
#                 'rows': 3,
#                 'placeholder': 'Enter delivery address'
#             }),
#         }
#
#     def clean_quantity(self):
#         quantity = self.cleaned_data.get('quantity')
#         spare_part = self.cleaned_data.get('spare_part')
#
#         if spare_part and quantity > spare_part.stock_quantity:
#             raise forms.ValidationError("Not enough stock available.")
#
#         return quantity


class SparePartReviewForm(forms.ModelForm):
    class Meta:
        model = SparePartReview
        exclude = ('customer', 'spare_part', 'created_at')

        widgets = {
            'rating': forms.Select(attrs={
                'class': 'form-control'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Write your review...'
            }),
        }
