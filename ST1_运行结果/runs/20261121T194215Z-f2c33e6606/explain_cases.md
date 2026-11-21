# ST1 检索案例（hazard_cat）

从 441 条 LR 多候选样本抽取 20 条，seed=42。
每案展示前三个候选，以及排在其后的真实标签。真值入选时，在 explain_ratings.csv 独立填写两位评分。
2 = 示例明显支持真实标签，1 = 部分相关，0 = 无关或误导。真值漏筛的案例不纳入示例评分。

## 1. Norco—Country Style Vanilla Custard

- ID：test:13，真实标签：biological
- LR 候选：allergens、biological
- 真实标签位置：2
- 候选 **allergens**
    - tfidf："Eastland Food Corp. Issues Allergy Alert on Undeclared Milk in Euro Custard Cakes"（train:1785，相似度 0.18）
    - tfidf："Anderson’s Frozen Custard issues Allergy Alert on Undeclared Peanuts in Pumpkin Ice Cream Pies"（train:1983，相似度 0.18）
- 候选 **biological**
    - tfidf："Country Fresh Voluntary Product Recall"（train:4472，相似度 0.23）
    - tfidf："Country Fresh Expands Voluntary Recall"（train:4481，相似度 0.22）

## 2. The Swan Brewery Company—Emu Export Cans of Beer

- ID：test:17，真实标签：chemical
- LR 候选：packaging defect、allergens、biological、foreign bodies、other hazard、fraud、chemical
- 真实标签位置：7
- 候选 **packaging defect**
    - tfidf："Pinwheel brand Pineapple Gose Beer and Wellington Brewery brand Mix Pack - Vol. 10 recalled due to potential bursting cans"（train:5177，相似度 0.31）
    - tfidf："Caffiend brand Cappuccino Stout Beer recalled due to bursting cans"（train:3498，相似度 0.26）
- 候选 **allergens**
    - tfidf："London Fields Brewery recalls Hackney Hopster Beer due to undeclared allergens"（train:3392，相似度 0.29）
    - tfidf："Peekay International Inc., Expands the Recall For Underclared Sulfites In “Swan Dried Apricot” And “Keshav Dry Apricot”"（train:3822，相似度 0.17）
- 候选 **biological**
    - tfidf："Swan Valley Cheese Company—Fetta Cheese Products"（train:114，相似度 0.30）
    - tfidf："Norpac Fisheries Export Recalls Shrimp Poke Due to Possible Health Risk"（train:4278，相似度 0.18）
- 候选 **chemical**
    - tfidf："Death Wish Coffee Co. Announces Recall of Nitro Cold Brew Cans From Retailers, Online Sales"（train:2356，相似度 0.11）
    - tfidf："Recall of Batches of NutsinBulk Sesame Seeds due to the Presence of the Unauthorised Pesticide Ethylene Oxide"（train:4778，相似度 0.10）

## 3. Xiao Trading Pty Ltd—Frozen Salted Seasoned Crab

- ID：test:18，真实标签：chemical
- LR 候选：biological、chemical、allergens、foreign bodies
- 真实标签位置：2
- 候选 **biological**
    - tfidf："T & D Trading Co Pty Ltd—Aroy-D—Mussaman curry soup"（train:242，相似度 0.18）
    - tfidf："Ballreich Snack Food Company Recalls Bar-B-Q Seasoned Potato Chips Because of Possible Health Risk"（train:5205，相似度 0.17）
- 候选 **chemical**
    - tfidf："Seasoned Tied Chicken recalled due to process residues"（train:4202，相似度 0.19）
    - tfidf："Ming Lee Trading Pty Ltd — Dried black dates"（train:2418，相似度 0.18）
- 候选 **allergens**
    - tfidf："Xiao Trading Pty Ltd—Mikko Ready Mix Coconut Milk Powder 150g"（train:1422，相似度 0.40）
    - tfidf："Daisho brand Seasoned Soup Base for Pot (Kimuchi Nabe Soup) recalled due to undeclared shrimp and crab"（train:2580，相似度 0.24）

## 4. Update on recall of lamb meat and offal

- ID：test:49，真实标签：chemical
- LR 候选：biological、chemical、allergens
- 真实标签位置：2
- 候选 **biological**
    - tfidf："2012 - UPDATE: Whole Foods Market recalls cheese because of possible health risk"（train:719，相似度 0.22）
    - tfidf："Update 1: Ferrero recalls a selection of Kinder products because of the possible presence of Salmonella"（train:5724，相似度 0.22）
- 候选 **chemical**
    - tfidf："Welsh Country Foods Ltd recalls certain batches of lamb meat and offal due to possible presence of veterinary medicine residues"（train:310，相似度 0.44）
    - tfidf："Update on Jumbo Palm Oil"（train:204，相似度 0.27）
- 候选 **allergens**
    - tfidf："Freshasia Foods recalls Lamb and Carrot Dumplings because of undeclared crustaceans"（train:4430，相似度 0.20）
    - tfidf："Al Shabrawy Meat Incorporated Recalls Meat and Poultry Products Due To Misbranding and Undeclared Allergens"（train:1839，相似度 0.19）

## 5. Wheylite—Various Food Products

- ID：test:52，真实标签：foreign bodies
- LR 候选：other hazard、biological、foreign bodies、fraud、chemical
- 真实标签位置：3
- 候选 **other hazard**
    - tfidf："baketime ltd recalls various branded biscuit, snack and confectionery products"（train:1593，相似度 0.24）
    - tfidf："Henry & Tenry Food Products brand Spring Rolls recalled due to undeclared milk"（train:4146，相似度 0.20）
- 候选 **biological**
    - tfidf："Nocelle Foods—Various Pistachio Products"（train:405，相似度 0.34）
    - tfidf："Various McCain brand frozen products recalled due to Salmonella and Listeria"（train:3094，相似度 0.34）
- 候选 **foreign bodies**
    - tfidf："Top Taste—Various products"（train:260，相似度 0.39）
    - tfidf："Mary's Pasta Products—various pasta products"（train:409，相似度 0.32）

## 6. Dorrien Wines Pty Ltd—XII Apostles Mildara Victoria Merlot 2007 vintage

- ID：test:58，真实标签：fraud
- LR 候选：allergens、chemical、biological、foreign bodies、packaging defect、other hazard、fraud
- 真实标签位置：7
- 候选 **allergens**
    - tfidf："B&G Foods Voluntarily Recalls a Limited Number of Jars of Victoria® Marinara Sauce Due to Possible Undeclared Cashew"（train:3358，相似度 0.24）
    - tfidf："2007 - private selection® ice cream recalled from ralphs and food 4 less stores in california"（train:422，相似度 0.16）
- 候选 **chemical**
    - tfidf："Recall of Certain Bottled Mineral Water in the United States and Canada (Updated on 12 March 2007)"（train:287，相似度 0.15）
    - tfidf："Recall of Certain Bottled Mineral Water in the United States and Canada (Updated on 26 March 2007)"（train:290，相似度 0.15）
- 候选 **biological**
    - tfidf："oct 6_ 2007 wi firm recalls ground beef products___"（train:306，相似度 0.17）
    - tfidf："Oct 11_ 2007 MO Firm Recalls Frozen Pot Pie Products___"（train:308，相似度 0.16）
- 候选 **fraud**
    - tfidf："Australian Vintage Limited—McGuigan Black Label 20th Anniversary Reserve 2011 Shiraz Cabernet Sauvignon"（train:699，相似度 0.18）
    - tfidf："Naturally Good Products Pty Ltd—Soy Carob Products"（train:194，相似度 0.11）

## 7. Heinz—BBQ Sauce with Honey and Black Pepper

- ID：test:64，真实标签：allergens
- LR 候选：allergens、foreign bodies、fraud、biological、chemical、packaging defect
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："Heinz—Dijon Mustard Sauce with Orange"（train:369，相似度 0.36）
    - tfidf："Heinz brand sauces recalled due to undeclared milk"（train:4077，相似度 0.25）
- 候选 **foreign bodies**
    - tfidf："heinz and tesco recall 7+ months heinz by nature baby food jars because a product purchased from tesco has been tampered with"（train:3956，相似度 0.24）
    - tfidf："Coles Group Ltd—You'll Love Coles branded thin BBQ Sausages, Bi-Lo branded BBQ thin BBQ sausages, Coles Smart-Buy branded BBQ Pack and Bi-Lo branded BBQ pack"（train:311，相似度 0.23）
- 候选 **fraud**
    - tfidf："Heinz—Dijon Mustard Sauce With a Hint of Orange"（train:404，相似度 0.31）
    - tfidf："The Real Lancashire Black Pudding Co Ltd recalls Black Pudding Slices due to a labelling error"（train:1471，相似度 0.18）

## 8. Spring Hill Pure Spring Water recalled due to the presence of E. coli

- ID：test:91，真实标签：biological
- LR 候选：biological、chemical、packaging defect
- 真实标签位置：1
- 候选 **biological**
    - tfidf："Coles—Farmland Natural Spring Water"（train:232，相似度 0.42）
    - tfidf："Spring Bay Seafoods Pty Ltd—Spring Bay Australian Mussels"（train:1586，相似度 0.35）
- 候选 **chemical**
    - tfidf："Schweppes Australia Pty Ltd—Cool Ridge Australian Spring Water"（train:522，相似度 0.30）
    - tfidf："Recall of “Chang Soda Water” due to presence of bromate"（train:4244，相似度 0.21）
- 候选 **packaging defect**
    - tfidf："Who-Rae Pty Ltd — Natural Spring Water Work Out Water 1L"（train:4261，相似度 0.32）
    - tfidf："Sapsucker brand The Original One - Organic Sparkling Tree Water recalled due to swelling cans"（train:4199，相似度 0.15）

## 9. ALDI—Brannans Butchery Thai Style Chicken Breast Kebabs 450g

- ID：test:177，真实标签：allergens
- LR 候选：allergens、biological
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："Inghams Enterprises Pty Limited—Brannans Butchery Thai Style Chicken Breast Kebabs"（train:925，相似度 0.72）
    - tfidf："Brannans Butchery Just Roast Pork Chinese BBQ"（train:1188，相似度 0.35）
- 候选 **biological**
    - tfidf："pinty's brand chicken breast products recalled due to listeria"（train:3024，相似度 0.20）
    - tfidf："Darragh's Plaza Butchery—Sliced Roast Beef"（train:185，相似度 0.18）

## 10. Mazza tinned sweet products recalled

- ID：test:183，真实标签：allergens
- LR 候选：allergens、biological
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："Sweet William Pty. Ltd — Various Sweet William Chocolates"（train:1840，相似度 0.40）
    - tfidf："Perfect Sweet Chocolate Bake Mix"（train:1674，相似度 0.33）
- 候选 **biological**
    - tfidf："Compliments brand Sweet Kale Blend recalled due to Listeria monocytogenes"（train:3840，相似度 0.37）
    - tfidf："Eat Smart brand Salad Shake Ups – Sweet Kale recalled due to Listeria monocytogenes"（train:3210，相似度 0.31）

## 11. Metcash Trading Limited Australasia—Black and Gold Apple Pie

- ID：test:191，真实标签：allergens
- LR 候选：foreign bodies、allergens、biological、fraud、chemical
- 真实标签位置：2
- 候选 **foreign bodies**
    - tfidf："Metcash Trading Ltd — Community Co Cookies & Cream Ice Cream 1L"（train:5061，相似度 0.26）
    - tfidf："Pure Pie Free Range Braised Beef, Red Wine and Rosemary Pie"（train:1046，相似度 0.20）
- 候选 **allergens**
    - tfidf："Metcash Trading Ltd—Liberty Gluten-Free Lamington Squares"（train:807，相似度 0.26）
    - tfidf："Duncan Mann—Black & Gold Choc sultanas"（train:274，相似度 0.24）
- 候选 **biological**
    - tfidf："Black & Gold—Sliced Shoulder Ham"（train:138，相似度 0.28）
    - tfidf："Metcash Food & Grocery Pty Ltd—IGA Baker’s Oven Choc Lamingtons 4 Pack"（train:1153，相似度 0.16）

## 12. Recall Notification Report 040-2014 (Pork Products)

- ID：test:201，真实标签：fraud
- LR 候选：fraud、foreign bodies
- 真实标签位置：1
- 候选 **fraud**
    - tfidf："Recall Notification Report (Salad Products)"（train:1330，相似度 0.63）
    - tfidf："Recall Notification Report 085-2014 (Spicy Sausage Pasta)"（train:1138，相似度 0.62）
- 候选 **foreign bodies**
    - tfidf："Recall Notification Report 063-2014 (Ground Beef Chub)"（train:1086，相似度 0.61）
    - tfidf："Recall Notification Report 023-2013"（train:796，相似度 0.46）

## 13. grand papa's inc. recalls fried pork skin products produced without benefit of inspection

- ID：test:238，真实标签：fraud
- LR 候选：fraud、allergens
- 真实标签位置：1
- 候选 **fraud**
    - tfidf："Canadian Firm Recalls Pork Products Produced Without Benefit of Inspection"（train:1141，相似度 0.44）
    - tfidf："Bonavista Foods Inc. Recalls Pork Products Produced Without Benefit Of Import Inspection"（train:1464，相似度 0.44）
- 候选 **allergens**
    - tfidf："New Jersey Firm Recalls Frozen Pasta Products Produced Without Benefit of Inspection"（train:810，相似度 0.34）
    - tfidf："Evans Food Group Recalls Ready-To-Eat Pork Skin Products due to Misbranding"（train:4223，相似度 0.29）

## 14. Thorntons recalls Hollow Milk Chocolate Jolly Santa

- ID：test:419，真实标签：foreign bodies
- LR 候选：allergens、other hazard、fraud、biological
- 真实标签位置：候选漏筛
- 候选 **allergens**
    - tfidf："Allergy Alert Issued by Santa Rosa Whole Foods Market for Undeclared Walnut, Milk and Eggs in “Hipster Chipster” Cookies"（train:3540，相似度 0.24）
    - tfidf："CocoaBelgian Milk Chocolate"（train:1101，相似度 0.20）
- 候选 **other hazard**
    - tfidf："Co-op is recalling its Hollow Milk Chocolate Santa due to possible product tampering"（train:2028，相似度 0.63）
    - tfidf："Green Field Farms Dairy Issues Voluntary Recall of Whole Chocolate Milk"（train:5310，相似度 0.13）
- 候选 **fraud**
    - tfidf："Co-op recalls its Hollow Milk Chocolate Bunny because of possible product tampering"（train:2079，相似度 0.43）
    - tfidf："Woolworths Limited—Home Brand Scorched Almonds Milk Chocolate"（train:301，相似度 0.13）

## 15. Northeast brand Beancurd Sheet and Dried Beancurd Strips recalled due to yeast

- ID：test:603，真实标签：biological
- LR 候选：chemical、biological、allergens、foreign bodies、fraud、packaging defect
- 真实标签位置：2
- 候选 **chemical**
    - tfidf："Cebu's Dried Fish brand Dried Silver Fish (Bol S Dilis) recalled due to histamine - Recalls, advisories and safety alerts – Canada.ca"（train:5852，相似度 0.20）
    - tfidf："Kerem brand "Feigen mit Reismehl" (dried figs) recalled due to ochratoxin A - Recalls, advisories and safety alerts – Canada.ca"（train:5796，相似度 0.14）
- 候选 **biological**
    - tfidf："Compliments brand Chicken Strips recalled due to Salmonella"（train:3503，相似度 0.40）
    - tfidf："Janes brand Pub Style Chicken Strips recalled due to Salmonella"（train:3146，相似度 0.31）
- 候选 **allergens**
    - tfidf："PC brand chicken strips - gluten free recalled due to undeclared gluten/wheat"（train:4423，相似度 0.29）
    - tfidf："Unmeatable brand Southern-style Breaded Strips recalled due to undeclared wheat"（train:4615，相似度 0.29）

## 16. Red Drago Dried Mud Fish 500g

- ID：test:666，真实标签：chemical
- LR 候选：allergens、chemical
- 真实标签位置：2
- 候选 **allergens**
    - tfidf："Motichoor Ladoo 500g"（train:3158，相似度 0.24）
    - tfidf："Naturally Good Deliciously Free Moist Chocolate Mud Cake Mix"（train:1579，相似度 0.23）
- 候选 **chemical**
    - tfidf："Cebu's Dried Fish brand Dried Silver Fish (Bol S Dilis) recalled due to histamine - Recalls, advisories and safety alerts – Canada.ca"（train:5852，相似度 0.28）
    - tfidf："Lei Phat Trading Pty Ltd—Frozen whole fish - Yellow Cat Fish Cleaned & Red Tilapia Gutted"（train:519，相似度 0.23）

## 17. u-kuva i-africa a taste of africa triple gift set recalled due to a production fault affecting the peri peri mombasa chilli sauce 125ml

- ID：test:734，真实标签：other hazard
- LR 候选：allergens、packaging defect、foreign bodies、biological、chemical
- 真实标签位置：候选漏筛
- 候选 **allergens**
    - tfidf："Chilli Sauce"（train:1206，相似度 0.30）
    - tfidf："Select Taste of Inspirations Wing Sauce Lots Recalled Due to Undeclared Allergen"（train:4898，相似度 0.19）
- 候选 **packaging defect**
    - tfidf："Recall of Green Giant Original Sweetcorn Due to Packaging Fault"（train:4204，相似度 0.17）
    - tfidf："Trader Joe's brand Triple Ginger Brew recalled due to bursting bottles"（train:1462，相似度 0.15）
- 候选 **foreign bodies**
    - tfidf："Mizkan America, Inc., Announces Voluntary Recall of Select Varieties/Production Codes of RAGÚ® Pasta Sauce"（train:3618，相似度 0.15）
    - tfidf："Top Taste—Various products"（train:260，相似度 0.15）

## 18. Recall of JLM Foods and JLM Family Butchers Meat, Meat Products and Meat Preparations Due to Processing in an Unapproved Establishment

- ID：test:769，真实标签：fraud
- LR 候选：fraud、biological、other hazard
- 真实标签位置：1
- 候选 **fraud**
    - tfidf："Recall of M and P Traditional Meat and Food Products – Smoked Meat Pieces and Hand Crafted Sausages"（train:3527，相似度 0.36）
    - tfidf："Ades Limited products handled and packaged in an unapproved establishment"（train:1145，相似度 0.36）
- 候选 **biological**
    - tfidf："Recall of Additional Smoked Meat Products sold at Finns Butchers’ Shop, Co. Cork Due to Processing in an Unapproved Facility"（train:2985，相似度 0.47）
    - tfidf："Bakkavor Foods USA, Inc. Recalls Meat and Poultry Products due to Possible Salmonella and Listeria Monocytogenes Contamination In Onions"（train:3123，相似度 0.29）
- 候选 **other hazard**
    - tfidf："Ades Limited products handled and packaged in an unapproved establishment"（train:1144，相似度 0.36）
    - tfidf："B & R Meat Processing Recalls Pork Products Due to Possible Processing Deviation and Staphylococcal Enterotoxin Contamination"（train:1261，相似度 0.35）

## 19. Lauria Specialty Sweets — Lauria Specialty Sweets Various Assorted Biscuits 150g and 190g

- ID：test:851，真实标签：allergens
- LR 候选：foreign bodies、allergens、biological、other hazard、chemical
- 真实标签位置：2
- 候选 **foreign bodies**
    - tfidf："Battistoni Italian Specialty Meats, LLC, Recalls Salami and Capocollo Products Due To Possible Foreign Matter Contamination"（train:2394，相似度 0.21）
    - tfidf："Fischer & Wieser Specialty Foods Issues Voluntary Recall of H-E-B Creamy Tomato Basil Soup"（train:5447，相似度 0.20）
- 候选 **allergens**
    - tfidf："Maid-Rite Specialty Foods, LLC. Recalls Beef Products Due to Misbranding and Undeclared Allergens"（train:2248，相似度 0.25）
    - tfidf："Maribel’s Sweets Issues Allergy Alert on Undeclared Milk Allergen in Product"（train:4642，相似度 0.25）
- 候选 **biological**
    - tfidf："Crescent Specialty Foods Inc. Recalls Raw Pistachios Because of Possible Health Risk"（train:1753，相似度 0.25）
    - tfidf："Cahill’s Farm Cheese Recalls Specialty Cheddar Cheese Due to Possible Health Risk"（train:5174，相似度 0.24）

## 20. Western Mixers Produce & Nuts, Inc. Recalls Gelson’s Yogurt Raisins Because of Possible Allergen Heath Risk

- ID：test:854，真实标签：allergens
- LR 候选：allergens、biological
- 真实标签位置：1
- 候选 **allergens**
    - tfidf："Lehi Valley Trading Company Issues Allergy Alert on Undeclared Peanut Allergen in Yogurt Raisins"（train:5631，相似度 0.29）
    - tfidf："Crunch Craving Yogurt Coated Raisins recalled due to undeclared peanuts"（train:1315，相似度 0.26）
- 候选 **biological**
    - tfidf："Spokane Produce Inc. Issues Recall of Products Containing Onions Because of Possible Health Risk"（train:4361，相似度 0.29）
    - tfidf："World Variety Produce, Inc. Voluntarily Recalls Organic Zucchini Because of Possible Health Risk"（train:5756，相似度 0.28）

