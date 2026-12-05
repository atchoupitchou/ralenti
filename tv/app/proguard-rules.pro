# kotlinx.serialization ships its own rules; keep our @Serializable models' serializers.
-keep,includedescriptorclasses class dev.highlights.tv.data.**$$serializer { *; }
-keepclassmembers class dev.highlights.tv.data.** { *** Companion; }
