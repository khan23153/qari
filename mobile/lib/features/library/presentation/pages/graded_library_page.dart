import 'package:flutter/material.dart';

import '../../data/library_models.dart';
import '../library_theme.dart';
import '../widgets/library_widgets.dart';
import 'hadith_reader_page.dart';

/// A paged index of attributed assessments, not the app's own verdicts.
class GradedLibraryPage extends StatefulWidget {
  const GradedLibraryPage({super.key, required this.env});
  final LibraryEnv env;

  @override
  State<GradedLibraryPage> createState() => _GradedLibraryPageState();
}

class _GradedLibraryPageState extends State<GradedLibraryPage> {
  String _filter = 'weak';
  int _page = 1;

  @override
  Widget build(BuildContext context) => LibraryThemed(
    env: widget.env,
    builder: (context, p) => Scaffold(
      backgroundColor: p.paper,
      appBar: AppBar(title: const Text('Weak & Fabricated Index')),
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 4),
            child: Text(
              'These are published assessments, not the app’s verdicts. Scholars may disagree. '
              'This index covers the editions available in Safha, not every narration ever graded.',
              style: TextStyle(color: p.muted, height: 1.4),
            ),
          ),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: Wrap(
              spacing: 8,
              children: [
                for (final (filter, label) in [
                  ('weak', 'Weak or fabricated'),
                  ('fabricated', 'Fabrication assessments'),
                ])
                  ChoiceChip(
                    label: Text(label),
                    selected: _filter == filter,
                    onSelected: (_) => setState(() {
                      _filter = filter;
                      _page = 1;
                    }),
                  ),
              ],
            ),
          ),
          Expanded(
            child: LibraryAsync<LibraryPage<HadithSummary>>(
              key: ValueKey('graded-$_filter-$_page'),
              palette: p,
              load: () => widget.env.repository.hadiths(graded: _filter, page: _page),
              builder: (context, data) => ListView(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
                children: [
                  Text('${data.total} matching entries'
                      '${data.fromBundledSnapshot ? ' · offline sample' : ''}',
                      style: TextStyle(color: p.muted)),
                  const SizedBox(height: 8),
                  if (data.items.isEmpty)
                    Text('No matching entries in the available source.',
                        style: TextStyle(color: p.ink)),
                  for (final h in data.items) ...[
                    HadithSummaryTile(
                      hadith: h,
                      palette: p,
                      onTap: () => Navigator.of(context).push(MaterialPageRoute(
                        builder: (_) => HadithReaderPage(env: widget.env, hadithId: h.id),
                      )),
                    ),
                    const SizedBox(height: 8),
                  ],
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      if (_page > 1)
                        TextButton(onPressed: () => setState(() => _page--),
                          child: const Text('Previous')),
                      if (data.hasNext)
                        TextButton(onPressed: () => setState(() => _page++),
                          child: const Text('Next page')),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    ),
  );
}
