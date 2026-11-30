package app.tenvia.ui

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.telephony.TelephonyManager
import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.tenvia.data.Guide
import app.tenvia.data.MatchResult
import app.tenvia.data.UpdateCheck
import java.util.Locale

private val Corner = RoundedCornerShape(14.dp)

/** Shown on every screen until guides are vetted. Honest about what this build is. */
@Composable
fun PrototypeBanner() {
    Column(
        Modifier
            .fillMaxWidth()
            .border(1.dp, Warning, Corner)
            .padding(horizontal = 14.dp, vertical = 10.dp)
    ) {
        Text("PROTOTYPE: NOT FOR REAL EMERGENCIES", color = Warning,
            style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.Bold)
        Text("Guides come from official government safety pages but haven't been reviewed by experts yet. If you can call or text emergency services, do that first.",
            style = MaterialTheme.typography.bodyMedium, color = Muted)
    }
}

/** The local emergency number, from the mobile network's country (then the SIM, then the phone's language setting). */
fun localEmergencyNumber(context: Context): String {
    val tm = runCatching { context.getSystemService(TelephonyManager::class.java) }.getOrNull()
    val country = listOf(
        runCatching { tm?.networkCountryIso }.getOrNull(),
        runCatching { tm?.simCountryIso }.getOrNull(),
        Locale.getDefault().country,
    ).firstOrNull { !it.isNullOrBlank() }?.uppercase() ?: ""
    return when (country) {
        "US", "CA", "PR", "MX" -> "911"
        "AU" -> "000"
        "NZ" -> "111"
        "GB", "UK", "IE", "HK", "MY", "SG" -> "999"
        else -> "112"
    }
}

/** Opens the phone's dialer with the emergency number typed in. It never places the call itself. */
@Composable
private fun CallEmergencyButton() {
    val context = LocalContext.current
    val number = remember { localEmergencyNumber(context) }
    Button(
        onClick = { runCatching { context.startActivity(Intent(Intent.ACTION_DIAL, Uri.parse("tel:$number"))) } },
        modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
        shape = Corner,
        colors = ButtonDefaults.buttonColors(containerColor = Danger, contentColor = Paper),
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text("Call $number", style = MaterialTheme.typography.labelLarge)
            Text("Opens your dialer. Emergency calls can use any carrier's network.",
                style = MaterialTheme.typography.bodySmall, color = Paper)
        }
    }
}

/** TEST BUILD: shown on the home screen when a newer test version is on GitHub (see UpdateCheck). */
@Composable
private fun UpdateNote() {
    val update = UpdateCheck.available ?: return
    if (UpdateCheck.dismissed) return
    val context = LocalContext.current
    Column(
        Modifier
            .fillMaxWidth()
            .background(ForestLight, Corner)
            .border(1.dp, Amber, Corner)
            .padding(14.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Text("New test version: ${update.version}", color = Amber,
            style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Bold)
        Text("Download it and install it over this one. No need to uninstall, and your app stays set up. It's a big download (about 1 GB), so use Wi-Fi.",
            style = MaterialTheme.typography.bodyMedium, color = Muted)
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp), modifier = Modifier.fillMaxWidth()) {
            OutlinedButton(
                onClick = { UpdateCheck.dismissed = true },
                modifier = Modifier.weight(1f).heightIn(min = 52.dp), shape = Corner,
            ) { Text("Not now", style = MaterialTheme.typography.labelLarge) }
            Button(
                onClick = {
                    runCatching {
                        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(update.pageUrl)))
                    }
                },
                modifier = Modifier.weight(1f).heightIn(min = 52.dp), shape = Corner,
                colors = ButtonDefaults.buttonColors(containerColor = Amber, contentColor = Forest),
            ) { Text("Download", style = MaterialTheme.typography.labelLarge) }
        }
    }
}

/** Topic groups for the home screen, in order. Guides not listed here go under "More". */
private val TopicGroups = listOf(
    "Someone is hurt or sick" to listOf(
        "bleeding", "cpr", "choking", "allergic-reaction", "heart-attack", "stroke", "seizure",
        "head-injury", "broken-bone", "burns", "snakebite", "bites-stings",
        "heat-illness", "hypothermia", "frostbite",
    ),
    "Lost or stranded" to listOf(
        "stay-or-move", "get-found", "stay-calm", "water", "cold-weather", "heat",
        "stranded-vehicle", "kids-group", "wildlife",
    ),
    "Weather and disasters" to listOf(
        "flood", "wildfire", "earthquake", "hurricane", "tsunami", "lightning", "high-wind",
        "winter-storm", "landslide", "avalanche", "volcano",
    ),
    "Water, ice and boats" to listOf(
        "rip-current", "someone-in-water", "fell-through-ice", "coast-tide", "boat-trouble",
    ),
    "At home" to listOf("house-fire", "carbon-monoxide", "gas-leak", "chemical-spill", "power-outage"),
    "Phone and getting help" to listOf("reach-help", "phone-battery", "emergency-numbers"),
)

private fun groupGuides(guides: List<Guide>): List<Pair<String, List<Guide>>> {
    val byId = guides.associateBy { it.id }
    val listed = TopicGroups.flatMap { it.second }.toSet()
    val groups = TopicGroups.map { (name, ids) -> name to ids.mapNotNull { byId[it] } }
    val rest = guides.filter { it.id !in listed && it.id != "crisis-lines" }
    return (groups + ("More" to rest)).filter { it.second.isNotEmpty() }
}

@Composable
fun HomeScreen(
    guides: List<Guide>,
    onSearch: (String) -> Unit,
    onOpenGuide: (Guide) -> Unit,
    onChat: () -> Unit = {},
) {
    var text by rememberSaveable { mutableStateOf("") }
    var open by rememberSaveable { mutableStateOf("") }
    val groups = remember(guides) { groupGuides(guides) }
    ScreenColumn {
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
            Text("Tenvia", style = MaterialTheme.typography.headlineLarge, color = Amber,
                modifier = Modifier.weight(1f).semantics { heading() })
            Text("Works offline", style = MaterialTheme.typography.bodyMedium, color = Muted)
        }
        PrototypeBanner()
        UpdateNote()
        CallEmergencyButton()

        SectionCard {
            Text("Talk it through", style = MaterialTheme.typography.titleLarge)
            Text("Describe what's happening and the on-phone AI answers with checked steps.",
                style = MaterialTheme.typography.bodyMedium, color = Muted)
            // TEST BUILD: free AI conversation with the on-phone AI.
            BigButton("Talk to Tenvia (AI test)") { onChat() }
        }

        SectionCard {
            Text("Search the guides", style = MaterialTheme.typography.titleLarge)
            Text("No AI, instant. Say it in your own words.",
                style = MaterialTheme.typography.bodyMedium, color = Muted)
            OutlinedTextField(
                value = text,
                onValueChange = { text = it },
                modifier = Modifier.fillMaxWidth().heightIn(min = 96.dp),
                textStyle = MaterialTheme.typography.bodyLarge,
                placeholder = { Text("For example: I'm lost and it's getting dark", color = Muted) },
            )
            BigButton("Find help", enabled = text.isNotBlank()) { onSearch(text) }
        }

        Spacer(Modifier.height(4.dp))
        Text("Or choose a topic", style = MaterialTheme.typography.titleLarge,
            modifier = Modifier.semantics { heading() })
        groups.forEach { (name, list) ->
            TopicGroup(name, list, expanded = open == name,
                onToggle = { open = if (open == name) "" else name }, onOpenGuide = onOpenGuide)
        }
    }
}

/** One collapsible group of topics. Only one is open at a time so the list stays short. */
@Composable
private fun TopicGroup(name: String, guides: List<Guide>, expanded: Boolean, onToggle: () -> Unit, onOpenGuide: (Guide) -> Unit) {
    Column(
        Modifier.fillMaxWidth()
            .background(Forest, Corner)
            .border(1.dp, if (expanded) Amber else ForestLight, Corner)
            .animateContentSize()
    ) {
        Row(
            Modifier.fillMaxWidth()
                .clickable(role = Role.Button, onClickLabel = if (expanded) "Close" else "Open") { onToggle() }
                .heightIn(min = 64.dp)
                .padding(horizontal = 16.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(name, style = MaterialTheme.typography.titleLarge, color = if (expanded) Amber else Paper)
                Text("${guides.size} guides", style = MaterialTheme.typography.bodyMedium, color = Muted)
            }
            Text(if (expanded) "−" else "+", fontSize = 30.sp, color = Amber)
        }
        if (expanded) {
            Column(
                Modifier.fillMaxWidth().padding(start = 10.dp, end = 10.dp, bottom = 10.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) { guides.forEach { g -> GuideButton(g) { onOpenGuide(g) } } }
        }
    }
}

@Composable
fun ResultsScreen(
    result: MatchResult,
    allGuides: List<Guide>,
    onOpenGuide: (Guide) -> Unit,
    onBack: () -> Unit,
) {
    ScreenColumn {
        result.outOfScope.forEach { oos ->
            Column(
                Modifier.fillMaxWidth()
                    .background(ForestLight, Corner)
                    .border(2.dp, Warning, Corner)
                    .padding(16.dp)
            ) {
                Text(oos.message, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)
            }
        }
        if (result.guides.isNotEmpty()) {
            Text("This may help", style = MaterialTheme.typography.headlineSmall, color = Amber,
                modifier = Modifier.semantics { heading() })
            result.guides.forEach { g -> GuideButton(g) { onOpenGuide(g) } }
        } else {
            Text("I couldn't match that to a guide. Choose the closest topic:",
                style = MaterialTheme.typography.bodyLarge)
            allGuides.filter { it.id != "crisis-lines" }.forEach { g -> GuideButton(g) { onOpenGuide(g) } }
        }
        OutlinedButton(onClick = onBack, modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp), shape = Corner) {
            Text("Back", style = MaterialTheme.typography.labelLarge)
        }
    }
}

@Composable
fun GuideScreen(guide: Guide, onDone: () -> Unit) {
    var step by rememberSaveable(guide.id) { mutableIntStateOf(0) }
    var showAll by rememberSaveable(guide.id) { mutableStateOf(false) }
    val last = guide.steps.lastIndex
    ScreenColumn {
        if (guide.draft) PrototypeBanner()
        Text(guide.title, style = MaterialTheme.typography.headlineSmall, color = Amber,
            modifier = Modifier.semantics { heading() })
        if (showAll) {
            guide.steps.forEachIndexed { i, s ->
                Row(
                    Modifier.fillMaxWidth().background(ForestLight, Corner).padding(16.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    StepNumber(i + 1)
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text(s.text, style = MaterialTheme.typography.bodyLarge)
                        if (s.sourceName.isNotEmpty())
                            Text("Source: ${s.sourceName}", style = MaterialTheme.typography.bodyMedium, color = Muted)
                    }
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp), modifier = Modifier.fillMaxWidth()) {
                OutlinedButton(
                    onClick = { showAll = false },
                    modifier = Modifier.weight(1f).heightIn(min = 64.dp), shape = Corner,
                ) { Text("One at a time", style = MaterialTheme.typography.labelLarge) }
                Button(
                    onClick = onDone,
                    modifier = Modifier.weight(1f).heightIn(min = 64.dp), shape = Corner,
                    colors = ButtonDefaults.buttonColors(containerColor = Amber, contentColor = Forest),
                ) { Text("Done", style = MaterialTheme.typography.labelLarge) }
            }
            return@ScreenColumn
        }
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
            Text("Step ${step + 1} of ${guide.steps.size}", style = MaterialTheme.typography.bodyMedium,
                color = Muted, modifier = Modifier.weight(1f))
            TextButton(onClick = { showAll = true }, modifier = Modifier.heightIn(min = 48.dp)) {
                Text("See all steps", style = MaterialTheme.typography.bodyMedium, color = Amber)
            }
        }
        LinearProgressIndicator(
            progress = { (step + 1f) / guide.steps.size },
            modifier = Modifier.fillMaxWidth().height(6.dp),
            color = Amber, trackColor = ForestLight,
        )
        val current = guide.steps[step]
        Column(
            Modifier.fillMaxWidth()
                .background(ForestLight, Corner)
                .heightIn(min = 200.dp)
                .padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            StepNumber(step + 1)
            Text(current.text, style = MaterialTheme.typography.bodyLarge.copy(fontSize = 22.sp, lineHeight = 31.sp))
            if (current.sourceName.isNotEmpty()) {
                Text("Source: ${current.sourceName}", style = MaterialTheme.typography.bodyMedium, color = Muted)
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp), modifier = Modifier.fillMaxWidth()) {
            OutlinedButton(
                onClick = { if (step > 0) step-- else onDone() },
                modifier = Modifier.weight(1f).heightIn(min = 64.dp), shape = Corner,
            ) { Text(if (step > 0) "Back" else "Close", style = MaterialTheme.typography.labelLarge) }
            Button(
                onClick = { if (step < last) step++ else onDone() },
                modifier = Modifier.weight(1f).heightIn(min = 64.dp), shape = Corner,
                colors = ButtonDefaults.buttonColors(containerColor = Amber, contentColor = Forest),
            ) { Text(if (step < last) "Next" else "Done", style = MaterialTheme.typography.labelLarge) }
        }
    }
}

@Composable
private fun StepNumber(n: Int) {
    Box(Modifier.size(36.dp).background(Amber, CircleShape), contentAlignment = Alignment.Center) {
        Text("$n", color = Forest, fontWeight = FontWeight.Bold, fontSize = 18.sp)
    }
}

@Composable
private fun SectionCard(content: @Composable () -> Unit) {
    Column(
        Modifier.fillMaxWidth().background(Forest, Corner).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) { content() }
}

@Composable
private fun ScreenColumn(content: @Composable () -> Unit) {
    Column(
        Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp, vertical = 16.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) { content() }
}

@Composable
private fun BigButton(label: String, enabled: Boolean = true, onClick: () -> Unit) {
    Button(
        onClick = onClick,
        enabled = enabled,
        modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
        shape = Corner,
        colors = ButtonDefaults.buttonColors(containerColor = Amber, contentColor = Forest),
    ) { Text(label, style = MaterialTheme.typography.labelLarge) }
}

@Composable
private fun GuideButton(guide: Guide, onClick: () -> Unit) {
    OutlinedButton(
        onClick = onClick,
        modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
        shape = Corner,
    ) {
        Column(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
            Text(guide.title, style = MaterialTheme.typography.titleLarge.copy(fontSize = 20.sp), color = Paper)
            Text(guide.summary, style = MaterialTheme.typography.bodyMedium, color = Muted)
        }
    }
}
