package dev.xmat5.epicknightstfc.item;

import com.magistuarmory.item.armor.ArmorType;
import com.magistuarmory.item.armor.ArmorTypes;
import dev.xmat5.epicknightstfc.EpicKnightsTFC;
import net.minecraft.resources.ResourceLocation;

public class AddonArmor {

    public static void init() {
        copy(ArmorTypes.KNIGHT, "dark_knight", "darkblued_knight", "fully_gilded_knight");
        copy(ArmorTypes.ARMET, "dark_armet", "darkblued_armet", "fully_gilded_armet");
        copy(ArmorTypes.STECHHELM, "dark_stechhelm", "fully_gilded_jousting_helmet");
        copy(ArmorTypes.JOUSTING, "dark_jousting", "fully_gilded_jousting");
        copy(ArmorTypes.SALLET, "dark_sallet", "darkblued_sallet", "fully_gilded_sallet", "gilded_dark_sallet", "gilded_sallet");
        copy(ArmorTypes.GOTHIC, "dark_gothic", "darkblued_gothic", "fully_gilded_gothic", "gilded_dark_gothic", "gilded_gothic");
        copy(ArmorTypes.MAXIMILIAN_HELMET, "dark_maximilian_helmet", "darkblued_maximilian_helmet", "fully_gilded_maximilian_helmet", "gilded_maximilian_helmet", "silvered_dark_maximilian_helmet");
        copy(ArmorTypes.MAXIMILIAN, "dark_maximilian", "darkblued_maximilian", "fully_gilded_maximilian", "gilded_maximilian", "silvered_dark_maximilian");
        copy(ArmorTypes.CHAINMAIL, "gilded_chainmail");
        copy(ArmorTypes.HALFARMOR, "gilded_half_armor", "silvered_dark_half_armor");
        copy(ArmorTypes.CRUSADER, "dark_crusader");
        copy(ArmorTypes.CEREMONIAL, "ceremonial_kastenbrust");
        copy(ArmorTypes.XIV_CENTURY_KNIGHT, "gilded_xivcenturyknight");
        copy(ArmorTypes.KASTENBRUST, "dark_kastenbrust", "darkblued_kastenbrust", "fully_gilded_kastenbrust");
        copy(ArmorTypes.GRAND_BASCINET, "dark_grand_bascinet", "fully_gilded_grand_bascinet", "gilded_grand_bascinet");
    }

    private static void copy(ArmorType source, String... names) {
        for (String name : names) {
            ArmorModifier.copyArmorType(source, ResourceLocation.fromNamespaceAndPath(EpicKnightsTFC.ADDON_ID, name));
        }
    }
}
