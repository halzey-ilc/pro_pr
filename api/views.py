from rest_framework import viewsets, status, generics, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.authtoken.models import Token

from .models import Category, Product, Customer, Order
from .serializers import (
    CategorySerializer, ProductSerializer, CustomerSerializer, UserSerializer,OrderSerializer
)
from .permissions import IsAdminOrReadOnly, IsOwnerReadOnly

User = get_user_model()

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().select_related('category')
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = 'id'

    @action(detail=False, methods=['get'])
    def latest(self, request):
        qs = self.get_queryset().order_by('-created_at')[:5]
        serializer = self.get_serializer(qs, many = True)
        return Response(serializer.data)
    

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class CustomerProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_object(self):
        customer = getattr(self.request.user, 'customer_profile', None)
        if not customer:
            customer = Customer.objects.create(user=self.request.user)
            return customer
        
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer 
    permission_classes = [permissions.IsAuthenticated, IsOwnerReadOnly]

    def get_queryset(self):
        if self.request.user.is_staff:
            return
        Order.objects.all().prefetch_related('Items_product')
        customer = getattr(self.request.user, 'customer_profile', None)

        if not customer:
            return Order.objects.none()
        return Order.objects.filter(customer=customer).prefetch_related('items_product')


    def perform_create(self, serializer):
        serializer.context ['request'] = self.request
        serializer.save()