import { Plus } from 'lucide-react-native';
import { useState } from 'react';
import { ActivityIndicator, FlatList, Text, TextInput, View } from 'react-native';
import type { WatchlistSummary } from '../../business/models';
import { WATCHLIST_NAME_MAX_LENGTH, useCreateWatchlist } from '../../business/useCases/createWatchlistUseCase';
import { useDeleteWatchlist } from '../../business/useCases/deleteWatchlistUseCase';
import { useWatchlists } from '../../business/useCases/listWatchlistsUseCase';
import { Button } from '../components/Button';
import { Column } from '../components/Column';
import { EmptyState } from '../components/EmptyState';
import { ErrorBanner } from '../components/ErrorBanner';
import { ErrorState } from '../components/ErrorState';
import { Header } from '../components/Header';
import { LoadingState } from '../components/LoadingState';
import { Screen } from '../components/Screen';
import { ACCENT } from '../components/theme';
import { WatchlistCard } from '../components/WatchlistCard';
import { countLabel, errorMessage } from '../format';

export function WatchlistListScreen() {
  const {
    data: watchlists,
    error,
    isPending,
    refetch,
    hasNextPage,
    fetchNextPage,
    isFetchingNextPage,
    isFetchNextPageError,
  } = useWatchlists();
  const createMutation = useCreateWatchlist();
  const deleteMutation = useDeleteWatchlist();
  const creating = createMutation.isPending;
  const [name, setName] = useState('');
  const [actionError, setActionError] = useState<string | null>(null);

  async function create() {
    if (creating || !name.trim()) return;
    setActionError(null);
    try {
      await createMutation.mutateAsync(name);
      setName('');
    } catch (err) {
      setActionError(`Could not create the watchlist: ${errorMessage(err)}`);
    }
  }

  async function remove(watchlist: WatchlistSummary) {
    setActionError(null);
    try {
      await deleteMutation.mutateAsync(watchlist.id);
    } catch (err) {
      setActionError(`Could not delete "${watchlist.name}": ${errorMessage(err)}`);
    }
  }

  return (
    <Screen>
      <Header
        title="Watchlists"
        subtitle={
          !watchlists
            ? 'NanoStreet'
            : `NanoStreet · ${hasNextPage ? `${watchlists.length}+ lists` : countLabel(watchlists.length, 'list')}`
        }
      >
        {watchlists && (
          <View className="flex-row gap-2">
            <TextInput
              accessibilityLabel="New watchlist name"
              placeholder="New watchlist name"
              placeholderTextColor="#94a3b8"
              value={name}
              onChangeText={setName}
              onSubmitEditing={create}
              maxLength={WATCHLIST_NAME_MAX_LENGTH}
              returnKeyType="done"
              className="h-12 min-w-0 flex-1 rounded-xl border border-slate-700 bg-slate-800 px-4 text-base text-white focus:border-teal-400"
            />
            <Button
              label={creating ? 'Creating…' : 'Create'}
              icon={Plus}
              onPress={create}
              disabled={creating || !name.trim()}
            />
          </View>
        )}
      </Header>

      {isPending && <LoadingState message="Loading watchlists…" />}
      {error && !watchlists && (
        <ErrorState title="Could not load watchlists" message={errorMessage(error)} onRetry={() => refetch()} />
      )}
      {watchlists && (
        <Column className="flex-1">
          {actionError && (
            <View className="px-5 pt-5">
              <ErrorBanner message={actionError} onDismiss={() => setActionError(null)} />
            </View>
          )}
          <FlatList
            data={watchlists}
            keyExtractor={(item) => String(item.id)}
            keyboardShouldPersistTaps="handled"
            contentContainerClassName="gap-3 p-5 pb-10"
            ListEmptyComponent={
              <EmptyState title="No watchlists yet" message="Create your first watchlist above to follow stocks and crypto." />
            }
            renderItem={({ item }) => <WatchlistCard watchlist={item} onDelete={() => remove(item)} />}
            onEndReachedThreshold={0.5}
            onEndReached={() => {
              if (hasNextPage && !isFetchingNextPage && !isFetchNextPageError) fetchNextPage();
            }}
            ListFooterComponent={
              isFetchingNextPage ? (
                <ActivityIndicator color={ACCENT} className="py-4" />
              ) : isFetchNextPageError ? (
                <View className="items-center gap-2 py-2">
                  <Text className="text-sm text-red-700">Could not load more watchlists</Text>
                  <Button label="Try again" variant="plain" onPress={() => fetchNextPage()} />
                </View>
              ) : undefined
            }
          />
        </Column>
      )}
    </Screen>
  );
}
