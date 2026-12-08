# kotlinx.serialization ships its own rules; keep our @Serializable models' serializers.
-keep,includedescriptorclasses class dev.highlights.tv.data.**$$serializer { *; }
-keepclassmembers class dev.highlights.tv.data.** { *** Companion; }

# coil-network-okhttp ships only a JVM build, whose default connectivity checker names
# coil3.PlatformContext (a typealias of Context on Android). We pass our own checker, so that
# code never runs.
-dontwarn coil3.PlatformContext
