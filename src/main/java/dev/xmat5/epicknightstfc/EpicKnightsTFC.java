package dev.xmat5.epicknightstfc;

import dev.xmat5.epicknightstfc.client.ClientInit;
import dev.xmat5.epicknightstfc.config.ConfigAntique;
import dev.xmat5.epicknightstfc.config.ConfigArmor;
import dev.xmat5.epicknightstfc.config.ConfigMain;
import dev.xmat5.epicknightstfc.item.ALArmor;
import dev.xmat5.epicknightstfc.item.AddonArmor;
import dev.xmat5.epicknightstfc.item.AddonParts;
import dev.xmat5.epicknightstfc.item.AntiqueItems;
import dev.xmat5.epicknightstfc.item.EKArmor;
import dev.xmat5.epicknightstfc.item.ModdedItems;
import dev.xmat5.epicknightstfc.item.ModelledItems;
import dev.xmat5.epicknightstfc.item.armor.ModArmorMaterials;
import dev.xmat5.epicknightstfc.misc.CreativeTab;
import dev.xmat5.epicknightstfc.misc.DataPackLoader;
import dev.xmat5.epicknightstfc.misc.OpenHelms;
import dev.xmat5.epicknightstfc.misc.RPLoader;
import me.shedaniel.autoconfig.AutoConfig;
import me.shedaniel.autoconfig.serializer.JanksonConfigSerializer;
import me.shedaniel.autoconfig.serializer.PartitioningSerializer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;

@Mod(EpicKnightsTFC.MODID)
public class EpicKnightsTFC {
    public static final String MODID = "epicknightstfc";
    public static final String ADDON_ID = "magistuarmoryaddon";

    public static ConfigMain CONFIG;
    public static ConfigArmor CONFIG_ARMOR;
    public static ConfigAntique CONFIG_ANTIQUE;

    public EpicKnightsTFC(IEventBus modEventBus) {
        AutoConfig.register(ConfigMain.class, PartitioningSerializer.wrap(JanksonConfigSerializer::new));
        CONFIG = AutoConfig.getConfigHolder(ConfigMain.class).getConfig();
        CONFIG_ARMOR = CONFIG.armor;
        CONFIG_ANTIQUE = CONFIG.antique_armor;
        EKArmor.init(CONFIG_ARMOR);
        ALArmor.init(CONFIG_ANTIQUE);
        if (ModList.get().isLoaded(ADDON_ID)) {
            AddonArmor.init();
        }
        CreativeTab.register(modEventBus);
        ModdedItems.INSTANCE.init();
        ModdedItems.weaponRegistry();
        ModelledItems.INSTANCE.init();
        ModelledItems.shieldRegistry();
        AntiqueItems.INSTANCE.init();
        AntiqueItems.weaponRegistry();
        boolean addon = ModList.get().isLoaded(ADDON_ID);
        if (addon) {
            AddonParts.register();
        }
        ModArmorMaterials.ARMOR_MATERIALS.register();
        modEventBus.addListener(DataPackLoader::onPackFinder);
        if (ModList.get().isLoaded(OpenHelms.MODID)) {
            modEventBus.addListener(EventPriority.LOWEST, OpenHelms::matchDurability);
        }
        if (FMLEnvironment.dist == Dist.CLIENT) {
            ClientInit.init();
            modEventBus.addListener(RPLoader::onPackFinder);
        }
    }
}
