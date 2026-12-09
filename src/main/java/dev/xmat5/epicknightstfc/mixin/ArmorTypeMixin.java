package dev.xmat5.epicknightstfc.mixin;

import com.magistuarmory.item.armor.ArmorType;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import dev.xmat5.epicknightstfc.item.ArmorModifier;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ArmorMaterial;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.function.Supplier;

@Mixin(value = ArmorType.class, remap = false)
public abstract class ArmorTypeMixin {
    @Redirect(method = "<init>(Ldev/architectury/registry/registries/DeferredRegister;Lnet/minecraft/resources/ResourceLocation;Lnet/minecraft/resources/ResourceLocation;FF[Ljava/lang/Integer;[Ljava/lang/Integer;ILnet/minecraft/core/Holder;ZZLjava/util/function/Supplier;)V", at = @At(value = "INVOKE", target = "Ldev/architectury/registry/registries/DeferredRegister;register(Lnet/minecraft/resources/ResourceLocation;Ljava/util/function/Supplier;)Ldev/architectury/registry/registries/RegistrySupplier;", remap = false), remap = false)
    private RegistrySupplier<ArmorMaterial> epicknightstfc$wrapMaterial(DeferredRegister<ArmorMaterial> register, ResourceLocation id, Supplier<ArmorMaterial> material) {
        return register.register(id, () -> ArmorModifier.apply(id, material.get()));
    }

    @Inject(method = "<init>(Ldev/architectury/registry/registries/DeferredRegister;Lnet/minecraft/resources/ResourceLocation;Lnet/minecraft/resources/ResourceLocation;FF[Ljava/lang/Integer;[Ljava/lang/Integer;ILnet/minecraft/core/Holder;ZZLjava/util/function/Supplier;)V", at = @At("TAIL"), remap = false)
    private void epicknightstfc$constructed(CallbackInfo ci) {
        ArmorModifier.onConstructed((ArmorType) (Object) this);
    }
}
