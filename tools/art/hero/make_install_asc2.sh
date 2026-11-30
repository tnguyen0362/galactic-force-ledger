#!/bin/sh
# usage: make_install_asc2.sh <Arch> <assetId>   -> install_Hero_Asc2_<Arch>.luau (run in Edit DM with a Studio claim)
cd "$(dirname "$0")"
ARCH="$1"; ID="$2"; LC=$(echo "$ARCH" | tr 'A-Z' 'a-z')
NAME="Hero_Asc2_$ARCH"
DATA=$(sed 's/^return {/local DATA = {/' "asc2_${LC}_data.luau")
HOLD=$(sed 's/^return {/local HOLDALL = {/' asc2_hold_data.luau)
awk -v id="$ID" -v data="$DATA" -v hold="$HOLD" -v name="$NAME" -v arch="$ARCH" '{ if ($0=="__DATA__") print data; else if ($0=="__HOLD__") print hold; else { gsub("__ASSET_ID__", id); gsub("__ART_SOURCE__", "Ascendancy infantry v2 " arch " (asc2_gen, weapon hold baked)"); gsub("__ARCH__", arch); gsub("Hero_Asc_Rifleman", name); print } }' install_asc2.tmpl.luau > "install_$NAME.luau"
echo wrote "install_$NAME.luau"
