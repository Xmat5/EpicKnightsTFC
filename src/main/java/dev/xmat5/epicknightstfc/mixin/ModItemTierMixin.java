package dev.xmat5.epicknightstfc.mixin;

import com.magistuarmory.item.ModItemTier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Tier;
import net.minecraft.world.level.block.Block;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = ModItemTier.class, remap = false)
public abstract class ModItemTierMixin {
    @Shadow(remap = false)
    @Final
    @Mutable
    private int uses;

    @Shadow(remap = false)
    @Final
    @Mutable
    private float attackDamageBonus;

    @Inject(method = "<init>(Ljava/lang/String;Lnet/minecraft/world/item/Tier;F)V", at = @At("TAIL"), remap = false)
    private void epicknightstfc$retuneVanillaTier(String name, Tier tier, float density, CallbackInfo ci) {
        if ("iron".equals(name)) {
            this.uses = 2200;
            this.attackDamageBonus = 2.5F;
        }
    }

    @Inject(method = "<init>(Ljava/lang/String;Lnet/minecraft/tags/TagKey;IFFILjava/lang/String;F)V", at = @At("TAIL"), remap = false)
    private void epicknightstfc$retuneModTier(String name, TagKey<Block> incorrectBlocks, int uses, float speed, float attackDamageBonus, int enchantmentValue, String repairTag, float density, CallbackInfo ci) {
        switch (name) {
            case "bronze" -> this.uses = 1200;
            case "copper" -> this.uses = 600;
            case "steel" -> {
                this.uses = 3300;
                this.attackDamageBonus = 3.5F;
            }
            case "tin", "silver" -> this.uses = 50;
            default -> {
            }
        }
    }
}
