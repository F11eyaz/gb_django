from rest_framework import serializers

from .models import Question, Answer, User, Application, Offer, TransportType, Client, Status, Category, Priority, \
    OfferStatus, Document, LoadingPoint, UnloadingPoint, City


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['answer', 'is_correct']


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ['category', 'question', 'answers']


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'bio', 'profile_pic', 'type', 'company_name')


class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('first_name', 'type', 'company_name', 'username', 'password')
        extra_kwargs = {
            'password': {'write_only': True}  # Ensure password is not sent in the response
        }


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('first_name', 'type', 'company_name', 'username')


class OfferSerializer(serializers.ModelSerializer):
    logistician = UserSerializer(read_only=True)
    orderNumber = serializers.CharField(allow_null=True, allow_blank=True)  # Разрешаем NULL и ""




    class Meta:
        model = Offer
        fields = ['id', 'created_date', 'logistician', 'price', 'comment', 'status', 'orderNumber']


class DocumentSerializer(serializers.ModelSerializer):
    offer_application_id = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            'id',
            'offer',
            'offer_application_id',
            'transport_type',
            'identity_front',
            'identity_back',
            'technical_passport_front',
            'technical_passport_back',
            'trailer_passport_front',
            'trailer_passport_back',
            'driving_license_front',
            'driving_license_back',
            'rental_agreement_ats',
            'rental_agreement_ats_2',
            'waybill',
            'employment_contract',
            'video_call_screenshot',
            'phone_check',
            'kaspi_kz_check',
            'get_contact_check',
            'technical_passport_call_check',
            'blacklist_check',
            'company_recommendations_check',
            'are_floors_even',
            'is_tent_intact',
            'has_seal_cable',
            'does_ref_support_mode',
            'is_ref_clean_no_smell',
            'has_self_writer',
            'is_physical_person',
            'phone_numbers',
            'uploaded_at'
        ]

    def get_offer_application_id(self, obj):
        return obj.offer.application.id if obj.offer and obj.offer.application else None


class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Status
        fields = ['id', 'name']


class OfferStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfferStatus
        fields = ['id', 'name', 'style']


class TransportTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransportType
        fields = ['id', 'name']


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['id', 'name']


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'name']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class PrioritySerializer(serializers.ModelSerializer):
    class Meta:
        model = Priority
        fields = ['id', 'name', 'description']


class OfferCreateSerializer(serializers.ModelSerializer):
    logistician_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    application_id = serializers.PrimaryKeyRelatedField(queryset=Application.objects.all(), write_only=True)

    class Meta:
        model = Offer
        fields = ['id', 'created_date', 'logistician_id', 'application_id', 'price', 'comment']

    def create(self, validated_data):
        logistician_id = validated_data.pop('logistician_id')
        application_id = validated_data.pop('application_id')
        validated_data['status_id'] = 2

        offer = Offer.objects.create(logistician=logistician_id, application=application_id, **validated_data)
        return offer


class LoadingPointSerializer(serializers.ModelSerializer):
    point = CitySerializer()

    class Meta:
        model = LoadingPoint
        fields = ['point', 'address']

    def create(self, validated_data):
        point_data = validated_data.pop('point')
        # Check if the city already exists; if it doesn't, create it.
        point, created = City.objects.get_or_create(**point_data)
        loading_point = LoadingPoint.objects.create(point=point, **validated_data)
        return loading_point


class UnloadingPointSerializer(serializers.ModelSerializer):
    point = CitySerializer()

    class Meta:
        model = UnloadingPoint
        fields = ['point', 'address']

    def create(self, validated_data):
        point_data = validated_data.pop('point')
        # Check if the city already exists; if it doesn't, create it.
        point, created = City.objects.get_or_create(**point_data)
        unloading_point = UnloadingPoint.objects.create(point=point, **validated_data)
        return unloading_point


class ApplicationSerializer(serializers.ModelSerializer):
    manager = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    client = serializers.PrimaryKeyRelatedField(queryset=Client.objects.all())
    transportType = serializers.PrimaryKeyRelatedField(queryset=TransportType.objects.all())
    offers = OfferSerializer(read_only=True, many=True)
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    priority = serializers.PrimaryKeyRelatedField(queryset=Priority.objects.all())
    loading_points = LoadingPointSerializer(many=True)
    unloading_points = UnloadingPointSerializer(many=True)

    def create(self, validated_data):
        loading_points_data = validated_data.pop('loading_points')
        unloading_points_data = validated_data.pop('unloading_points')

        application = Application.objects.create(**validated_data)

        for loading_point_data in loading_points_data:
            point_serializer = LoadingPointSerializer(data=loading_point_data)
            if point_serializer.is_valid(raise_exception=True):
                point_serializer.save(application=application)

        for unloading_point_data in unloading_points_data:
            point_serializer = UnloadingPointSerializer(data=unloading_point_data)
            if point_serializer.is_valid(raise_exception=True):
                point_serializer.save(application=application)

        return application

    def update(self, instance, validated_data):
        loading_points_data = validated_data.pop('loading_points')
        unloading_points_data = validated_data.pop('unloading_points')

        instance.manager = validated_data.get('manager', instance.manager)
        instance.client = validated_data.get('client', instance.client)
        instance.transportType = validated_data.get('transportType', instance.transportType)
        instance.category = validated_data.get('category', instance.category)
        instance.priority = validated_data.get('priority', instance.priority)
        instance.save()

        # Handle the loading points
        instance.loading_points.all().delete()
        for loading_point_data in loading_points_data:
            point_data = loading_point_data.pop('point')
            point, created = City.objects.get_or_create(**point_data)
            LoadingPoint.objects.create(application=instance, point=point, **loading_point_data)

        # Handle the unloading points
        instance.unloading_points.all().delete()
        for unloading_point_data in unloading_points_data:
            point_data = unloading_point_data.pop('point')
            point, created = City.objects.get_or_create(**point_data)
            UnloadingPoint.objects.create(application=instance, point=point, **unloading_point_data)

        return instance

    class Meta:
        model = Application
        fields = ['id', 'date', 'created_at', 'updated_at', 'manager', 'client', 'transportType',
                  'loading_points', 'unloading_points', 'priority', 'cargo', 'size',
                  'weight', 'price', 'offers', 'category', 'state', 'cancel_reason']
