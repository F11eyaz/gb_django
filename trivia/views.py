from django.contrib.auth.hashers import make_password
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.parsers import FileUploadParser
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Question, User, Application, Status, Client, \
    TransportType, Category, Priority, OfferStatus, Offer, Document, City
from .serializers import QuestionSerializer, UserSerializer, ApplicationSerializer, StatusSerializer, ClientSerializer, \
    TransportTypeSerializer, CategorySerializer, PrioritySerializer, OfferStatusSerializer, OfferSerializer, \
    OfferCreateSerializer, DocumentSerializer, UserCreateSerializer, UserUpdateSerializer, CitySerializer

import logging

logger = logging.getLogger(__name__)



class QuestionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(is_active=True)
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]


class LogistsViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(type="LOGIST", is_active=True)
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]


class StatusViewSet(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer
    permission_classes = [IsAuthenticated]


class OfferStatusViewSet(viewsets.ModelViewSet):
    queryset = OfferStatus.objects.all()
    serializer_class = OfferStatusSerializer
    permission_classes = [IsAuthenticated]


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]


class TransportTypeViewSet(viewsets.ModelViewSet):
    queryset = TransportType.objects.all()
    serializer_class = TransportTypeSerializer
    permission_classes = [IsAuthenticated]


class CityViewSet(viewsets.ModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer
    permission_classes = [IsAuthenticated]


class CategoryTypeViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]


class PriorityViewSet(viewsets.ModelViewSet):
    queryset = Priority.objects.all()
    serializer_class = PrioritySerializer
    permission_classes = [IsAuthenticated]


class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]


class OfferViewSet(viewsets.ModelViewSet):
    queryset = Offer.objects.all()
    serializer_class = OfferSerializer

    @action(detail=False, methods=['get'])
    def list_by_order(self, request):
        order_number = request.query_params.get('orderNumber')
        if not order_number:
            return Response({"error": "orderNumber is required"}, status=400)

        offers = self.queryset.filter(orderNumber=order_number)
        serializer = self.get_serializer(offers, many=True)
        return Response(serializer.data)


class UpdateOfferStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, offer_id):
        try:
            offer = Offer.objects.select_related('application').get(id=offer_id)
        except Offer.DoesNotExist:
            return Response({"error": "Offer not found"}, status=status.HTTP_404_NOT_FOUND)

        # Check if the status to be updated is 5
        status_to_update = request.data.get("status")
        if status_to_update == 5:
            # If yes, update the related application's is_finished attribute
            application = offer.application
            application.state = 'FINISHED'
            application.save()

            # Fetch other offers for the same application with status 5 and change their status to 4
            other_offers_with_status_5 = Offer.objects.filter(application=application, status=5).exclude(id=offer_id)
            for other_offer in other_offers_with_status_5:
                other_offer.status_id = 4  # Assuming the ID for status 4 is '4'
                other_offer.save()

        # We're only updating the status_id, so only provide that field to the serializer
        serializer = OfferSerializer(offer, data={"status": status_to_update}, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CancelOfferView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, offer_id):
        try:
            offer = Offer.objects.select_related('application').get(id=offer_id)
        except Offer.DoesNotExist:
            return Response({"error": "Offer not found"}, status=status.HTTP_404_NOT_FOUND)

        application = offer.application
        application.state = 'ACTIVE'
        application.save()

        # We're only updating the status_id, so only provide that field to the serializer
        serializer = OfferSerializer(offer, data={"status": 4}, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DocumentUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_class = (FileUploadParser,)

    def get_object(self, offer_id):
        return get_object_or_404(Document, offer__id=offer_id)

    def get(self, request, offer_id):
        document = self.get_object(offer_id)
        file_serializer = DocumentSerializer(document)
        return Response(file_serializer.data, status=status.HTTP_200_OK)

    def post(self, request, offer_id):
        offer = get_object_or_404(Offer, pk=offer_id)
        data = request.data.copy()
        data['offer'] = offer_id

        file_serializer = DocumentSerializer(data=data)

        if file_serializer.is_valid():
            file_serializer.save()

            return Response(file_serializer.data, status=status.HTTP_201_CREATED)
        return Response(file_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, offer_id):
        document = self.get_object(offer_id)
        data = request.data.copy()
        data['offer'] = offer_id

        file_serializer = DocumentSerializer(document, data=data)

        if file_serializer.is_valid():
            file_serializer.save()
            return Response(file_serializer.data, status=status.HTTP_200_OK)
        return Response(file_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DocumentFixView(APIView):
    permission_classes = [IsAuthenticated]
    parser_class = (FileUploadParser,)

    def get_object(self, offer_id):
        return get_object_or_404(Document, offer__id=offer_id)

    def get(self, request, offer_id):
        document = self.get_object(offer_id)
        file_serializer = DocumentSerializer(document)
        return Response(file_serializer.data, status=status.HTTP_200_OK)

    def post(self, request, offer_id):
        offer = get_object_or_404(Offer, pk=offer_id)
        data = request.data.copy()
        data['offer'] = offer_id

        file_serializer = DocumentSerializer(data=data)

        if file_serializer.is_valid():
            file_serializer.save()

            offer.status_id = 3
            offer.save()

            return Response(file_serializer.data, status=status.HTTP_201_CREATED)
        return Response(file_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, offer_id):
        offer = get_object_or_404(Offer, pk=offer_id)
        document = self.get_object(offer_id)
        data = request.data.copy()
        data['offer'] = offer_id

        file_serializer = DocumentSerializer(document, data=data)

        if file_serializer.is_valid():
            file_serializer.save()

            offer.status_id = 3
            offer.save()

            return Response(file_serializer.data, status=status.HTTP_200_OK)
        return Response(file_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, offer_id):
        document = self.get_object(offer_id)
        offer = get_object_or_404(Offer, pk=offer_id)

        if document:
            document.delete()
            offer.status_id = 2
            offer.save()
            return Response({'message': 'Document and offer status updated successfully'},
                            status=status.HTTP_204_NO_CONTENT)

        return Response({'error': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)


class UserRegistration(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # Hash the password before saving
            logger.debug(f"Raw password for {user.username}: {user.password}")
            user.set_password(user.password)
            user.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except User.DoesNotExist:
            raise Http404

    def put(self, request, pk):
        user = self.get_object(pk)
        data = request.data.copy()
        # Remove password from the data to avoid overwriting
        data.pop('password', None)
        serializer = UserUpdateSerializer(user, data=data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminSetUserInactiveView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            raise Http404

    def post(self, request, user_id):
        user = self.get_object(user_id)
        user.is_active = False
        user.save()
        return Response({"message": "User set to inactive"}, status=status.HTTP_200_OK)


class AdminChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        # Get the new password from the request
        new_password = request.data.get('new_password')

        # Find the user by ID
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Validate the new password (you can add more validation here if required)
        if not new_password or len(new_password) < 8:
            print("new_password")
            print(new_password)
            return Response({'error': 'New password must be at least 8 characters long.'}, status=status.HTTP_400_BAD_REQUEST)

        # Set new password
        user.password = make_password(new_password)
        user.save()

        return Response({'success': f'Password for user {user.username} updated successfully.'})


class UserLogIn(ObtainAuthToken):

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token = Token.objects.get(user=user)
        return Response({
            'token': token.key,
            'id': user.pk,
            'username': user.username
        })


class CancelApplicationView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, application_id):
        try:
            application = Application.objects.get(id=application_id)

            # Ensure the application is currently ACTIVE
            if application.state != 'ACTIVE':
                return Response({"error": "Application is not in the ACTIVE state."},
                                status=status.HTTP_400_BAD_REQUEST)

            cancel_reason = request.data.get("cancel_reason")
            if not cancel_reason:
                return Response({"error": "Cancel reason is required."},
                                status=status.HTTP_400_BAD_REQUEST)

            application.state = 'CANCELLED'
            application.cancel_reason = cancel_reason
            application.save()

            return Response({"success": "Application state updated successfully."},
                            status=status.HTTP_200_OK)
        except Application.DoesNotExist:
            return Response({"error": "Application not found."},
                            status=status.HTTP_404_NOT_FOUND)
