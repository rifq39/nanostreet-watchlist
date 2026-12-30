import { FlatList, Text, View } from 'react-native';
import { useWatchlist } from '../../business/useCases/getWatchlistUseCase';
import { Column } from '../components/Column';
import { EmptyState } from '../components/EmptyState';
import { ErrorState } from '../components/ErrorState';
import { Header } from '../components/Header';
import { LoadingState } from '../components/LoadingState';
import { Screen } from '../components/Screen';
import { Tag } from '../components/Tag';
import { ASSET_STYLES } from '../components/theme';
import { countLabel, errorMessage } from '../format';

export function WatchlistDetailScreen({ id }: { id: number }) {
  const { data: watchlist, error, isPending, refetch } = useWatchlist(id);

  return (
    <Screen>
      <Header
        showBack
        title={watchlist?.name ?? 'Watchlist'}
        subtitle={watchlist ? countLabel(watchlist.items.length, 'asset') : undefined}
      />
      {isPending && <LoadingState message="Loading watchlist…" />}
      {error && !watchlist && (
        <ErrorState title="Could not load this watchlist" message={errorMessage(error)} onRetry={() => refetch()} />
      )}
      {watchlist && (
        <Column className="flex-1">
          <FlatList
            data={watchlist.items}
            keyExtractor={(item) => item.asset_id}
            contentContainerClassName="gap-3 p-5 pb-10"
            ListEmptyComponent={
              <EmptyState title="This watchlist is empty" message="Assets you add will show up here." />
            }
            renderItem={({ item }) => (
              <View className="flex-row items-center gap-4 rounded-2xl border border-slate-200 bg-white p-4">
                <View className={`h-11 w-11 items-center justify-center rounded-full ${ASSET_STYLES[item.type].box}`}>
                  <Text className={`text-base font-bold ${ASSET_STYLES[item.type].text}`}>{item.symbol[0]}</Text>
                </View>
                <View className="flex-1">
                  <Text className="text-base font-semibold text-slate-900">{item.symbol}</Text>
                  <Text className="text-sm text-slate-500" numberOfLines={1}>
                    {item.name}
                  </Text>
                </View>
                <Tag label={ASSET_STYLES[item.type].label} type={item.type} />
              </View>
            )}
          />
        </Column>
      )}
    </Screen>
  );
}
