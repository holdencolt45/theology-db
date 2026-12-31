"""Bibliographic author/work rows. No theological text is generated here."""

from __future__ import annotations

AUTHORS: list[tuple] = [
    ("early-church", "Early Church (traditional attribution)", None, None, "early church", "catholic/ecumenical", "Anonymous historic creed."),
    ("nicaea-constantinople", "Councils of Nicaea and Constantinople", None, None, "early church", "catholic/ecumenical", "Nicene Creed received form."),
    ("chalcedon", "Council of Chalcedon", None, None, "early church", "catholic/ecumenical", "Chalcedonian Definition, 451."),
    ("westminster-assembly", "Westminster Assembly", None, None, "Reformation", "reformed/presbyterian", None),
    ("particular-baptists", "Elders and brethren of the Particular Baptist churches", None, None, "Reformation", "reformed baptist", None),
    ("guido-de-bres", "Guido de Brès", 1522, 1567, "Reformation", "reformed", None),
    ("heidelberg-authors", "Zacharias Ursinus and Caspar Olevianus", None, None, "Reformation", "reformed", "Traditional principal authors of the Heidelberg Catechism."),
    ("synod-of-dort", "Synod of Dort", None, None, "Reformation", "reformed", None),
    ("john-gill", "John Gill", 1697, 1771, "18th century", "particular baptist", None),
    ("matthew-henry", "Matthew Henry", 1662, 1714, "17th-18th century", "presbyterian", None),
    ("john-calvin", "John Calvin", 1509, 1564, "Reformation", "reformed", "English: Calvin Translation Society via CrossWire CalvinCommentaries."),
]

WORKS: list[tuple] = [
    ("apostles-creed", "early-church", "Apostles' Creed", None, "catholic/ecumenical", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 apostles", "creed", "en"),
    ("nicene-creed", "nicaea-constantinople", "Nicene Creed", 381, "catholic/ecumenical", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 nicene381", "creed", "en"),
    ("chalcedonian-definition", "chalcedon", "Chalcedonian Definition", 451, "catholic/ecumenical", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 chalcedon451", "creed", "en"),
    ("athanasian-creed", "early-church", "Athanasian Creed", None, "catholic/ecumenical", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 athanasian", "creed", "en"),
    ("lbcf-1689", "particular-baptists", "Second London Baptist Confession of Faith (1689)", 1689, "reformed baptist", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 lbcf1689", "confession", "en"),
    ("wcf-1646", "westminster-assembly", "Westminster Confession of Faith", 1646, "reformed/presbyterian", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 wcf1646", "confession", "en"),
    ("wlc-1647", "westminster-assembly", "Westminster Larger Catechism", 1647, "reformed/presbyterian", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 wlc", "catechism", "en"),
    ("wsc-1647", "westminster-assembly", "Westminster Shorter Catechism", 1647, "reformed/presbyterian", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 wsc", "catechism", "en"),
    ("belgic-1561", "guido-de-bres", "Belgic Confession", 1561, "reformed", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 belgic1561", "confession", "en"),
    ("heidelberg-1563", "heidelberg-authors", "Heidelberg Catechism", 1563, "reformed", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 heidelberg", "catechism", "en"),
    ("dort-1619", "synod-of-dort", "Canons of Dort", 1619, "reformed", "Public Domain / CC0 (symbolics.dev)", "symbolics.dev v1 dort1619", "confession", "en"),
    ("gill-exposition", "john-gill", "John Gill's Exposition of the Bible", 1746, "particular baptist", "Public Domain", "HelloAO john-gill complete.json (CC Public Domain Mark 1.0)", "commentary", "en"),
    ("henry-commentary", "matthew-henry", "Matthew Henry's Commentary on the Whole Bible", 1710, "presbyterian", "Public Domain", "CrossWire SWORD MHC.zip", "commentary", "en"),
    ("calvin-commentaries", "john-calvin", "John Calvin's Commentaries", 1550, "reformed", "Public Domain", "CrossWire SWORD CalvinCommentaries.zip", "commentary", "en"),
]

DOC_TO_WORK = {
    "apostles": "apostles-creed",
    "nicene381": "nicene-creed",
    "chalcedon451": "chalcedonian-definition",
    "athanasian": "athanasian-creed",
    "lbcf1689": "lbcf-1689",
    "wcf1646": "wcf-1646",
    "wlc": "wlc-1647",
    "wsc": "wsc-1647",
    "belgic1561": "belgic-1561",
    "heidelberg": "heidelberg-1563",
    "dort1619": "dort-1619",
}
